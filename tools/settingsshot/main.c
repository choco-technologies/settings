#include "dmod.h"
#include "dmosi.h"
#include "libdmview.h"
#include "dmdrvi_ioctl.h"
#include "settings_model.h"
#include <string.h>

/*
 * settingsshot - the interface on a PC: the real view, the real application logic (src/ui.c) and the stub backend, drawn by libdmview into
 * an off-screen buffer of the display's format (RGB565) and written as pictures. It plays the part of the display service (dmview)
 * and of the touch panel, so a page of the interface can be looked at and tested without the board.
 *
 *   settingsshot <view.dmv> <out directory> <step>...
 *
 * steps:   shot:<name>      write <name>.ppm (what libdmview drew) and <name>-mono.ppm (what the e-paper shows of it)
 *          click:<x>,<y>    a touch and its lifting
 *          emit:<name>:<value>  an event as if libdmview_key sent it (char, key, mods)
 *          swipe:<x0>,<y0>,<x1>,<y1>  a finger that moves from the first point to the second
 *          press:<x>,<y>    a touch that stays (a pressed button); release: lifts it
 *          wait:<ms>        let the time pass (timers, the toast)
 *          expect:<name>[:<value>]  the last event of the view was that one (else the exit code says so)
 *          threshold:<n>    from now on the e-paper's picture is white from the luminance n (default 128)
 */

#define SCREEN_W    480U        /* the default size (the e-paper); size:<w>x<h> sets another one, up to the maximum */
#define SCREEN_H    700U
#define SCREEN_MAX_W 480U
#define SCREEN_MAX_H 800U
#define STEP_MS     16U

typedef struct
{
    libdmview_t         view;
    uint16_t            pixels[SCREEN_MAX_W * SCREEN_MAX_H];
    uint32_t            w, h;           /* the size of the screen */
    libdmview_surface_t surface;
    uint32_t            now;
    uint32_t            claim;
    settings_t*         model;
    const char*         out;
    char                last[LIBDMVIEW_EVENT_NAME_MAX];    /* the last event of the view */
    int32_t             last_value;
    uint16_t            held_x, held_y; /* where press: touched */
    uint32_t            threshold;      /* a pixel is white when its luminance is at least this (the e-paper's) */
} shot_t;

/* 5-6-5 to 8 bits: the top bits repeated, so that white is 255 */
static void rgb(uint16_t p, uint8_t* r, uint8_t* g, uint8_t* b)
{
    *r = (uint8_t)(((p >> 11) & 31U) * 255U / 31U);
    *g = (uint8_t)(((p >> 5) & 63U) * 255U / 63U);
    *b = (uint8_t)((p & 31U) * 255U / 31U);
}

static int write_ppm(const shot_t* s, const char* name, bool mono)
{
    char path[200];
    Dmod_SnPrintf(path, sizeof(path), "%s/%s%s.ppm", s->out, name, mono ? "-mono" : "");
    void* f = Dmod_FileOpen(path, "w");
    if (f == NULL)
    {
        Dmod_Printf("settingsshot: cannot write %s\n", path);
        return -1;
    }
    char header[32];
    int len = Dmod_SnPrintf(header, sizeof(header), "P6\n%u %u\n255\n", s->w, s->h);
    (void)Dmod_FileWrite(header, 1, (size_t)len, f);
    uint8_t row[SCREEN_MAX_W * 3U];
    for (uint32_t y = 0; y < s->h; y++)
    {
        for (uint32_t x = 0; x < s->w; x++)
        {
            uint8_t r, g, b;
            rgb(s->pixels[y * s->w + x], &r, &g, &b);
            if (mono)
                r = g = b = ((r * 299U + g * 587U + b * 114U) / 1000U >= s->threshold) ? 255U : 0U;
            row[x * 3U] = r;
            row[x * 3U + 1U] = g;
            row[x * 3U + 2U] = b;
        }
        (void)Dmod_FileWrite(row, 1, (size_t)s->w * 3U, f);
    }
    Dmod_FileClose(f);
    return 0;
}

/* The events the view emitted since: the application runs them (and sets properties, which are taken in at the next update) */
/* A decimal number at the start of text; *end is where it ended (dmod modules have no strtol) */
static long number(const char* text, const char** end)
{
    long v = 0;
    while (*text >= '0' && *text <= '9')
        v = v * 10 + (*text++ - '0');
    if (end != NULL)
        *end = text;
    return v;
}

static void run_events(shot_t* s)
{
    libdmview_event_t ev;
    while (libdmview_wait_event(s->claim, &ev, 0) == 0)
    {
        Dmod_Printf("event %s %d\n", ev.name, (int)ev.value);
        Dmod_SnPrintf(s->last, sizeof(s->last), "%s", ev.name);
        s->last_value = ev.value;
        (void)settings_event(s->model, ev.name, ev.value, s->now);
    }
}

static void frame(shot_t* s)
{
    libdmview_rect_t changed;
    (void)libdmview_update(s->view, s->now);
    (void)libdmview_render(s->view, &s->surface, &changed);
}

static void settle(shot_t* s, uint32_t ms)
{
    for (uint32_t t = 0; t < ms; t += STEP_MS)
    {
        s->now += STEP_MS;
        run_events(s);
        frame(s);
    }
}

static void touch(shot_t* s, uint16_t x, uint16_t y, uint8_t event)
{
    dmdrvi_input_state_t st;
    memset(&st, 0, sizeof(st));
    if (event != DMDRVI_INPUT_CONTACT_UP + 1)
    {
        st.contact_count = 1;
        st.contacts[0].x = x;
        st.contacts[0].y = y;
        st.contacts[0].event = event;
    }
    (void)libdmview_input(s->view, &st, s->now);
}

/* A finger down at x0,y0 that moves to x1,y1 in steps of a few pixels and is lifted */
static void swipe(shot_t* s, long x0, long y0, long x1, long y1)
{
    touch(s, (uint16_t)x0, (uint16_t)y0, DMDRVI_INPUT_CONTACT_DOWN);
    settle(s, 3 * STEP_MS);
    for (int k = 1; k <= 10; k++)
    {
        touch(s, (uint16_t)(x0 + (x1 - x0) * k / 10), (uint16_t)(y0 + (y1 - y0) * k / 10), DMDRVI_INPUT_CONTACT_MOVE);
        settle(s, 2 * STEP_MS);
    }
    touch(s, (uint16_t)x1, (uint16_t)y1, DMDRVI_INPUT_CONTACT_UP);
    settle(s, 3 * STEP_MS);
    touch(s, 0, 0, DMDRVI_INPUT_CONTACT_UP + 1);
    settle(s, 3 * STEP_MS);
}

static void click(shot_t* s, uint16_t x, uint16_t y)
{
    touch(s, x, y, DMDRVI_INPUT_CONTACT_DOWN);
    settle(s, 3 * STEP_MS);
    touch(s, x, y, DMDRVI_INPUT_CONTACT_UP);
    settle(s, 3 * STEP_MS);
    touch(s, 0, 0, DMDRVI_INPUT_CONTACT_UP + 1);                /* nothing touches */
    settle(s, 3 * STEP_MS);
}


/* The radio that is made up: five networks, not connected */
static int f_status(void* c, dmdrvi_wifi_status_t* st) { (void)c; memset(st, 0, sizeof(*st)); st->state = DMDRVI_WIFI_STATE_IDLE; return 0; }
static int f_scan(void* c, dmdrvi_wifi_ap_t* aps, uint16_t max, uint16_t* count)
{
    (void)c; (void)max;
    static const char names[6][24] = { "", "Xiavery", "Xiavery_3GHz", "Xiavery_Huawei_5GHz", "klopsiki", "kam.." };    /* (no table of pointers: a module is not relocated on a PC) */
    static const int rssi[] = { -55, -55, -57, -67, -85, -87 };
    memset(aps, 0, sizeof(*aps) * 6);
    for (int i = 0; i < 6; i++)
    {
        strcpy(aps[i].ssid, names[i]);
        aps[i].rssi = (int8_t)rssi[i];
        aps[i].auth = DMDRVI_WIFI_AUTH_WPA2;
    }
    *count = 6;
    return 0;
}
static int f_ok(void* c) { (void)c; return 0; }
static int f_conn(void* c, const char* a, const char* b) { (void)c; (void)a; (void)b; return 0; }
static int f_en(void* c, bool e) { (void)c; (void)e; return 0; }
static int f_save(void* c, const char* a, const char* b) { (void)c; (void)a; (void)b; return 0; }
static int f_forget(void* c, const char* a) { (void)c; (void)a; return 0; }
static bool f_saved(void* c, const char* a) { (void)c; (void)a; return false; }
static int f_load(void* c, const char* a, char* p, size_t n) { (void)c; (void)a; (void)p; (void)n; return -2; }
static int m_get(void* c, settings_mesh_state_t* st) { (void)c; memset(st, 0, sizeof(*st)); return -2; }

static unsigned g_failures;
static void sink_int(void* c, const char* name, int32_t v)
{
    if (libdmview_prop_set_int(*(uint32_t*)c, name, v) != 0) { Dmod_Printf("set_int %s -> fails\n", name); g_failures++; }
}
static void sink_text(void* c, const char* name, const char* v)
{
    if (libdmview_prop_set_string(*(uint32_t*)c, name, v) != 0) { Dmod_Printf("set_text %s -> fails\n", name); g_failures++; }
}

int main(int argc, char* argv[])
{
    if (argc < 3)
    {
        Dmod_Printf("Usage: settingsshot <view.dmv> <out directory> [shot:<name> | click:<x>,<y> | wait:<ms>]...\n");
        return 1;
    }
    static shot_t s;
    memset(&s, 0, sizeof(s));
    s.out = argv[2];
    s.threshold = 128U;
    s.w = SCREEN_W;
    s.h = SCREEN_H;
    for (int i = 3; i < argc; i++)          /* size:<w>x<h> - before everything, the surface is made from it */
    {
        const char* end;
        if (strncmp(argv[i], "size:", 5) == 0)
        {
            long w = number(argv[i] + 5, &end);
            long h = (end != NULL && *end == 'x') ? number(end + 1, NULL) : 0;
            if (w > 0 && h > 0 && w <= (long)SCREEN_MAX_W && h <= (long)SCREEN_MAX_H)
            {
                s.w = (uint32_t)w;
                s.h = (uint32_t)h;
            }
        }
    }
    s.surface = (libdmview_surface_t){ s.pixels, s.w, s.h, s.w * 2U, DMDRVI_GFX_PIXEL_FORMAT_RGB565 };

    libdmview_display_t display = libdmview_display_register("shot");
    int status = 0;
    if (display == NULL || libdmview_claim("shot", argv[1], &s.claim) != 0)
    {
        Dmod_Printf("settingsshot: cannot claim the display\n");
        return 2;
    }
    s.view = libdmview_open(argv[1], &status);
    if (s.view == NULL)
    {
        Dmod_Printf("settingsshot: cannot open %s (%d)\n", argv[1], status);
        return 2;
    }
    (void)libdmview_attach(s.view, display);
    settings_wifi_ops_t ops = { 0, f_status, f_scan, f_conn, f_ok, f_en, f_save, f_forget, f_saved, f_load };
    settings_mesh_ops_t mesh_ops;
    memset(&mesh_ops, 0, sizeof(mesh_ops));
    mesh_ops.get = m_get;
    settings_sink_t sink = { &s.claim, sink_int, sink_text };
    s.model = Dmod_Malloc(sizeof(*s.model));
    settings_init(s.model, &ops, &mesh_ops, &sink);
    settle(&s, 200);

    int failed = 0;
    for (int i = 3; i < argc; i++)
    {
        const char* step = argv[i];
        if (strncmp(step, "shot:", 5) == 0)
        {
            failed += write_ppm(&s, step + 5, false) != 0;
            failed += write_ppm(&s, step + 5, true) != 0;
        }
        else if (strncmp(step, "click:", 6) == 0)
        {
            const char* end;
            long x = number(step + 6, &end);
            long y = (*end == ',') ? number(end + 1, NULL) : 0;
            click(&s, (uint16_t)x, (uint16_t)y);
        }
        else if (strncmp(step, "swipe:", 6) == 0)
        {
            const char* end = step + 6;
            long v[4];
            for (int k = 0; k < 4; k++)
            {
                v[k] = number(end, &end);
                if (*end == ',')
                    end++;
            }
            swipe(&s, v[0], v[1], v[2], v[3]);
        }
        else if (strncmp(step, "emit:", 5) == 0)
        {
            /* An event as if the claim's view (or libdmview_key) sent it: emit:<name>:<value> */
            libdmview_event_t ev;
            memset(&ev, 0, sizeof(ev));
            size_t n = 0;
            while (step[5 + n] != '\0' && step[5 + n] != ':' && n < sizeof(ev.name) - 1U)
            {
                ev.name[n] = step[5 + n];
                n++;
            }
            ev.value = (step[5 + n] == ':') ? (int32_t)number(step + 5 + n + 1, NULL) : 0;
            (void)settings_event(s.model, ev.name, ev.value, s.now);
            settle(&s, 300);
        }
        else if (strncmp(step, "int:", 4) == 0 || strncmp(step, "text:", 5) == 0)
        {
            /* int:<name>:<value> / text:<name>:<value> - a property set by hand */
            bool is_int = step[0] == 'i';
            const char* q = step + (is_int ? 4 : 5);
            char name[64];
            size_t n = 0;
            while (q[n] != '\0' && q[n] != ':' && n < sizeof(name) - 1U)
            {
                name[n] = q[n];
                n++;
            }
            name[n] = '\0';
            if (is_int)
                sink_int(&s.claim, name, (int32_t)number(q + n + 1, NULL));
            else
                sink_text(&s.claim, name, q + n + 1);
            settle(&s, 100);
        }
        else if (strncmp(step, "expect:", 7) == 0)
        {
            const char* colon = step + 7;
            size_t length = 0;
            while (colon[length] != '\0' && colon[length] != ':')
                length++;
            bool value_given = colon[length] == ':';
            bool ok = strlen(s.last) == length && strncmp(s.last, colon, length) == 0 &&
                      (!value_given || s.last_value == (int32_t)number(colon + length + 1, NULL));
            if (!ok)
            {
                Dmod_Printf("settingsshot: expected %s, the last event was %s %d\n", step + 7, s.last, (int)s.last_value);
                failed++;
            }
        }
        else if (strncmp(step, "size:", 5) == 0)
            continue;                       /* (taken before the steps) */
        else if (strncmp(step, "threshold:", 10) == 0)
            s.threshold = (uint32_t)number(step + 10, NULL);
        else if (strncmp(step, "press:", 6) == 0)
        {
            const char* end;
            long x = number(step + 6, &end);
            long y = (*end == ',') ? number(end + 1, NULL) : 0;
            touch(&s, (uint16_t)x, (uint16_t)y, DMDRVI_INPUT_CONTACT_DOWN);
            settle(&s, 3 * STEP_MS);
            s.held_x = (uint16_t)x;
            s.held_y = (uint16_t)y;
        }
        else if (strcmp(step, "release") == 0)
        {
            touch(&s, s.held_x, s.held_y, DMDRVI_INPUT_CONTACT_UP);
            settle(&s, 3 * STEP_MS);
            touch(&s, 0, 0, DMDRVI_INPUT_CONTACT_UP + 1);
            settle(&s, 3 * STEP_MS);
        }
        else if (strncmp(step, "wait:", 5) == 0)
            settle(&s, (uint32_t)number(step + 5, NULL));
        else
        {
            Dmod_Printf("settingsshot: unknown step %s\n", step);
            failed++;
        }
    }
    if (g_failures != 0)
    {
        Dmod_Printf("settingsshot: %u properties the view does not take\n", g_failures);
        failed++;
    }
    Dmod_Free(s.model);
    libdmview_close(s.view);
    (void)libdmview_release(s.claim);
    libdmview_display_unregister(display);
    return failed;
}
