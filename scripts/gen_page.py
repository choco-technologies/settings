#!/usr/bin/env python3
"""Generates screens/480x800/index.html - the page of Settings for the 480x800 colour screen (the rent of the phone: 480 x 700).

The converter lays a page out as a browser does but has no data-* attributes and no script that builds elements, so the rows of the lists are written
out one by one: this script does it. Run it from the root of the repository after changing the layout below:

    python3 scripts/gen_page.py > screens/480x800/index.html

The contract with the application (names of properties and events) is the same as the e-paper page's: docs/contract.md.
"""

W, H = 480, 700
ROWS = 5            # SETTINGS_ROWS of src/settings_model.h
CHOICE_ROWS = 5     # SETTINGS_CHOICE_ROWS

def svg(path, size=24, extra=''):
    return ('<svg viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="currentColor" stroke-width="1.9" '
            'stroke-linecap="round" stroke-linejoin="round" %s>%s</svg>' % (size, size, extra, path))

ICON = {
    'back':    '<path d="M15 5l-7 7 7 7"/>',
    'go':      '<path d="M9 5l7 7-7 7"/>',
    'refresh': '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/>',
    'wifi':    '<path d="M2 9a15 15 0 0 1 20 0"/><path d="M5.5 12.5a10 10 0 0 1 13 0"/><path d="M9 16a5 5 0 0 1 6 0"/><circle cx="12" cy="19.5" r="1.2"/>',
    'lock':    '<rect x="5" y="11" width="14" height="9" rx="2.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    'check':   '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'lora':    '<circle cx="12" cy="12" r="1.8"/><path d="M7.5 7.5a6.4 6.4 0 0 0 0 9"/><path d="M16.5 7.5a6.4 6.4 0 0 1 0 9"/><path d="M4.5 4.5a10.6 10.6 0 0 0 0 15"/><path d="M19.5 4.5a10.6 10.6 0 0 1 0 15"/>',
}

out = []
def w(s=''):
    out.append(s)

CSS = '''
*{box-sizing:border-box;margin:0;padding:0}
body{background:#10131d;color:#fff;font:15px Inter,sans-serif;display:grid;place-items:center;height:100dvh;overflow:hidden}
#settings{width:480px;height:700px;position:relative;overflow:hidden;background:#17243e;isolation:isolate}
.wall{position:absolute;left:0;top:0;width:480px;height:700px;z-index:-1;background:radial-gradient(ellipse at 85% 8%,#b5a5f9 0,transparent 42%),radial-gradient(ellipse at 8% 75%,#377f93 0,transparent 55%),linear-gradient(145deg,#19223e,#49477b 45%,#122b42)}
.page{position:absolute;left:0;top:0;width:480px;height:700px;opacity:0;pointer-events:none}
.page.active{opacity:1;pointer-events:auto}
.hidden{opacity:0;pointer-events:none}
.a{position:absolute}
.nowrap{white-space:nowrap;overflow:hidden}
.glass{position:absolute;border-radius:24px;background:#e8efff1c;border:1px solid #ffffff2c}
.press:active{background:#e8efff3c}
.wifi-row:active,.wifi-row.selected{background:#626cce}
.circle{position:absolute;width:48px;height:48px;border-radius:24px;background:#e8efff1c;border:1px solid #ffffff2c;color:#fff}
.circle:active{background:#e8efff3c}
.circle svg{position:absolute;left:11px;top:11px}
.ptitle{position:absolute;left:84px;top:20px;width:300px;height:44px;font-size:30px;font-weight:600;line-height:44px;letter-spacing:-1px}
.lbl{position:absolute;font-size:20px;font-weight:600;line-height:26px}
.sub{position:absolute;font-size:15px;font-weight:400;line-height:20px;color:#c2d0eb}
.eyebrow{position:absolute;font-size:12px;font-weight:600;line-height:16px;letter-spacing:2px;color:#c2d0eb}
.tile{position:absolute;left:16px;top:16px;width:52px;height:52px;border-radius:16px;color:#fff;box-shadow:inset 0 1px 1px #fff4,0 7px 18px #0003}
.tile svg{position:absolute;left:13px;top:13px}
.t-wifi{background:linear-gradient(135deg,#43cea2,#185a9d)}
.t-lora{background:linear-gradient(135deg,#ffb86b,#d6568e)}
.go{position:absolute;color:#c2d0eb}
.sw{position:absolute;left:352px;top:24px;width:64px;height:36px;border-radius:18px;background:#ffffff33;border:1px solid #ffffff3c}
.swon{position:absolute;left:0;top:0;width:62px;height:34px;border-radius:17px;background:linear-gradient(135deg,#43cea2,#2d9d84)}
.knob{position:absolute;top:3px;width:28px;height:28px;border-radius:14px;background:#fff;box-shadow:0 2px 6px #0004}
.btn{position:absolute;height:56px;border-radius:22px;background:#e8efff1c;border:1px solid #ffffff2c;font-size:18px;font-weight:600;line-height:54px;text-align:center}
.btn:active{background:#e8efff3c}
.btn.go2{background:linear-gradient(135deg,#7b8cff,#a479c4);border:0;line-height:56px}
#pw-connect:active{background:#626cce}
#pw-connect.connecting{background:#454e93;pointer-events:none}
#pw-status.connecting{color:#dbe5ff}
.btn.danger{color:#ff9d94;background:#ff5a4a1c;border:1px solid #ff9d9455}
.bar{position:absolute;width:6px;border-radius:3px;background:#ffffff40}
.lit{background:#fff}
.field{position:absolute;border-radius:22px;background:#0a122a55;border:1px solid #ffffff33}
.ftext{position:absolute;font-size:22px;font-weight:400;line-height:32px}
.curbg{position:absolute;left:-1px;top:-1px;width:440px;height:70px;border-radius:24px;background:#43cea233;border:1px solid #43cea2aa}
.acc{color:#43cea2}
.warn{color:#ffd166}
'''

def circle_btn(idv, x, icon, cls=''):
    return '<div class="circle %s" id="%s" style="left:%dpx;top:20px">%s</div>' % (cls, idv, x, svg(ICON[icon], 26))

def header(title, back_id, title_id=None, extra=''):
    t = '<div class="ptitle nowrap"%s>%s</div>' % ((' id="%s"' % title_id) if title_id else '', title)
    return circle_btn(back_id, 20, 'back') + t + extra

def switch(idv, y, label, status_id, status_text, sw_prefix, on):
    s = '<div class="glass" style="left:20px;top:%dpx;width:440px;height:84px">' % y
    s += '<div class="lbl" style="left:24px;top:14px;width:300px">%s</div>' % label
    s += '<div class="sub nowrap" id="%s" style="left:24px;top:46px;width:340px">%s</div>' % (status_id, status_text)
    s += '<div class="sw" id="%s">' % idv
    # (the markup is the state of the initial value of the property: a value that does not change is no event)
    s += '<div class="swon%s" id="%s-on"></div>' % ('' if on else ' hidden', sw_prefix)
    s += '<div class="knob%s" id="%s-knob-off" style="left:3px"></div><div class="knob%s" id="%s-knob-on" style="left:31px"></div>' % (' hidden' if on else '', sw_prefix, '' if on else ' hidden', sw_prefix)
    s += '</div></div>'
    return s

def item(idv, y, label, value_id, value, icon, tint, hidden=False):
    return ('<div class="glass press%s" id="%s" style="left:20px;top:%dpx;width:440px;height:84px">'
            '<div class="tile %s">%s</div>'
            '<div class="lbl" style="left:84px;top:15px;width:290px">%s</div>'
            '<div class="sub nowrap" id="%s" style="left:84px;top:44px;width:290px">%s</div>'
            '<div class="go" style="left:402px;top:30px">%s</div></div>'
            % (' hidden' if hidden else '', idv, y, tint, svg(ICON[icon], 26), label, value_id, value, svg(ICON['go'], 24)))

def setting_row(idv, y, label, value_id, value, h=72):
    return ('<div class="glass press" id="%s" style="left:20px;top:%dpx;width:440px;height:%dpx">'
            '<div class="sub" style="left:24px;top:10px;width:340px">%s</div>'
            '<div class="lbl nowrap" id="%s" style="left:24px;top:%dpx;width:350px">%s</div>'
            '<div class="go" style="left:402px;top:%dpx">%s</div></div>'
            % (idv, y, h, label, value_id, 32, value, (h - 24) // 2, svg(ICON['go'], 24)))

# ---------------------------------------------------------------------------------------------------------------------------- pages
w('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Settings</title><link rel="stylesheet" href="../../assets/fonts/inter.css"><style>')
w(CSS.strip())
w('</style></head><body>')
w('<div id="settings"><div class="wall"></div>')

# 0 - the list of settings
w('<div class="page active" id="main">')
w('<div class="ptitle nowrap" style="left:24px;top:20px">Settings</div>')
w(item('open-wifi', 84, 'Wi-Fi', 'main-wifi', 'Not connected', 'wifi', 't-wifi'))
w(item('open-mesh', 180, 'LoRa', 'main-mesh', 'Off', 'lora', 't-lora'))
w('</div>')

# 1 - Wi-Fi
w('<div class="page" id="wifi">')
w(header('Wi-Fi', 'wifi-back', extra=circle_btn('scan', 412, 'refresh') + '<div class="circle hidden" id="scan-busy" style="left:412px;top:20px;background:#43cea244;border:1px solid #43cea2aa"></div>'))
w(switch('sw-box', 84, 'Wi-Fi', 'wifi-status', 'Not connected', 'sw', True))      # wifi.on starts as 1
w('<div class="eyebrow" style="left:28px;top:182px">NETWORKS</div>')
for i in range(ROWS):
    y = 206 + i * 82
    r = 'r%d' % i
    s = '<div class="glass wifi-row" id="%s" style="left:20px;top:%dpx;width:440px;height:70px">' % (r, y)
    s += '<div class="curbg hidden" id="%s-cur"></div>' % r
    for j, bh in enumerate((10, 16, 22, 28)):
        s += '<div class="bar" style="left:%dpx;top:%dpx;height:%dpx"></div>' % (22 + j * 9, 21 + 28 - bh, bh)
    for j, bh in enumerate((10, 16, 22, 28)):
        s += '<div class="bar lit hidden" id="%s-b%d" style="left:%dpx;top:%dpx;height:%dpx"></div>' % (r, j + 1, 22 + j * 9, 21 + 28 - bh, bh)
    s += '<div class="lbl nowrap" id="%s-ssid" style="left:74px;top:12px;width:300px">Home network</div>' % r
    s += '<div class="sub nowrap" id="%s-sub" style="left:74px;top:40px;width:300px">WPA2, saved</div>' % r
    s += '<div class="go" id="%s-lock" style="left:400px;top:23px">%s</div>' % (r, svg(ICON['lock'], 24))
    s += '<div class="acc" id="%s-tick" style="position:absolute;left:400px;top:23px">%s</div>' % (r, svg(ICON['check'], 24))
    s += '</div>'
    w(s)
w('</div>')

# 2 - the password (all of it above y = 400: the on-screen keyboard takes the strip under it)
w('<div class="page" id="password">')
w(header('Password', 'pw-back'))
w('<div class="glass" style="left:20px;top:84px;width:440px;height:68px"><div class="acc" style="position:absolute;left:20px;top:20px">%s</div>'
  '<div class="lbl nowrap" id="pw-ssid" style="left:60px;top:21px;width:370px">Home network</div></div>' % svg(ICON['wifi'], 28))
w('<div class="field" style="left:20px;top:166px;width:440px;height:76px"><div class="eyebrow" style="left:22px;top:12px">PASSWORD</div>'
  '<div class="ftext nowrap" id="pw-text" style="left:22px;top:34px;width:380px">***|</div></div>')
w('<div class="btn" id="pw-show" style="left:20px;top:258px;width:150px"><span id="pw-show-t">Show</span></div>')
w('<div class="btn go2" id="pw-connect" style="left:182px;top:258px;width:278px">Connect</div>')
w('<div class="sub nowrap" id="pw-hint" style="left:28px;top:330px;width:424px">Type the password, Enter connects</div>')
w('<div class="lbl nowrap warn" id="pw-status" style="left:28px;top:356px;width:424px;font-size:18px;line-height:24px">Connecting...</div>')
w('</div>')

# 3 - a network that is connected or kept
w('<div class="page" id="network">')
w(header('Network', 'nt-back'))
w('<div class="glass" style="left:20px;top:84px;width:440px;height:92px"><div class="lbl nowrap" id="nt-ssid" style="left:24px;top:16px;width:392px">Home network</div>'
  '<div class="sub nowrap" id="nt-state" style="left:24px;top:52px;width:392px">Connected</div></div>')
w('<div class="btn" id="nt-disconnect" style="left:20px;top:196px;width:440px">Disconnect</div>')
w('<div class="btn danger" id="nt-forget" style="left:20px;top:266px;width:440px">Forget this network</div>')
w('</div>')

# 4 - LoRa (the mesh)
w('<div class="page" id="mesh">')
w(header('LoRa', 'mesh-back'))
w(switch('msw-box', 84, 'MeshCore', 'mesh-status', 'Listening', 'msw', False))   # mesh.on starts as 0
w(setting_row('mesh-preset', 184, 'Region', 'mesh-preset-v', 'EU/UK narrow'))
w(setting_row('mesh-radio', 268, 'Frequency, bandwidth, SF, CR', 'mesh-numbers', '869.618 MHz, 62.5 kHz, SF8'))
w(setting_row('mesh-name', 352, 'Name of this node', 'mesh-name-v', 'DMOD node'))
w('<div class="glass" style="left:20px;top:436px;width:440px;height:92px"><div class="sub" style="left:24px;top:14px;width:240px">Transmit power</div>'
  '<div class="lbl nowrap" id="mesh-power-v" style="left:24px;top:40px;width:240px">14 dBm</div></div>')
w('<div class="btn" id="mesh-down" style="left:276px;top:454px;width:80px;font-size:28px">-</div>')
w('<div class="btn" id="mesh-up" style="left:366px;top:454px;width:80px;font-size:28px">+</div>')
w('</div>')

# 5 - the name of this node
w('<div class="page" id="mesh-name-page">')
w(header('Node name', 'mn-back'))
w('<div class="field" style="left:20px;top:100px;width:440px;height:76px"><div class="eyebrow" style="left:22px;top:12px">NAME OF THIS NODE</div>'
  '<div class="ftext nowrap" id="mn-text" style="left:22px;top:34px;width:380px">DMOD node|</div></div>')
w('<div class="btn go2" id="mn-save" style="left:20px;top:194px;width:440px">Save</div>')
w('<div class="sub nowrap" id="mn-hint" style="left:28px;top:266px;width:424px">Type the name, Enter saves</div>')
w('<div class="lbl nowrap warn" id="mn-status" style="left:28px;top:292px;width:424px;font-size:18px;line-height:24px"></div>')
w('</div>')

# 6 - the numbers of the radio
w('<div class="page" id="mesh-radio-page">')
w(header('Radio', 'rd-back'))
for i, (idv, label) in enumerate((('rd-freq', 'Frequency'), ('rd-bw', 'Bandwidth'), ('rd-sf', 'Spreading factor'), ('rd-cr', 'Coding rate'), ('rd-ph', 'Path hash size'))):
    w(setting_row(idv, 84 + i * 80, label, idv + '-v', '', h=72))
w('<div class="sub nowrap" id="rd-note" style="left:28px;top:496px;width:424px">The region of these numbers is Custom</div>')
w('</div>')

# 7 - a list to choose from
w('<div class="page" id="choice">')
w(header('Region', 'ch-back', title_id='ch-title'))
for i in range(CHOICE_ROWS):
    w('<div class="glass press" id="ch%d" style="left:20px;top:%dpx;width:440px;height:60px"><div class="lbl nowrap" id="ch%d-t" style="left:24px;top:17px;width:392px">Option</div></div>' % (i, 84 + i * 68, i))
w('<div class="btn" id="ch-prev" style="left:20px;top:440px;width:110px">%s</div>' % svg(ICON['back'], 26, 'style="position:absolute;left:42px;top:14px"'))
w('<div class="sub nowrap" id="ch-info" style="left:140px;top:458px;width:200px;text-align:center">1-5 of 8</div>')
w('<div class="btn" id="ch-next" style="left:350px;top:440px;width:110px">%s</div>' % svg(ICON['go'], 26, 'style="position:absolute;left:42px;top:14px"'))
w('</div>')

w('</div>')

SCRIPT = r'''
<script src="../../assets/dmod.js"></script>
<script>
/* The behaviour of the page (compiled by todmvs). It knows nothing of the radio: what it shows comes from the properties that the application sets
 * (dmod.prop), what the user does goes to it as events (dmod.emit) - src/settings_model.c is on the other side; the names are the contract (docs/contract.md). */
const ROWS = %(rows)d, CHOICE_ROWS = %(choice)d;
const pages = [document.getElementById('main'), document.getElementById('wifi'), document.getElementById('password'), document.getElementById('network'),
               document.getElementById('mesh'), document.getElementById('mesh-name-page'), document.getElementById('mesh-radio-page'), document.getElementById('choice')];
function shown(el, on) { if (on) el.classList.remove('hidden'); else el.classList.add('hidden'); }
function text(id, prop) { const el = document.getElementById(id); dmod.onchange(prop, () => el.innerText = dmod.get(prop)); }
function tap(id, name) { document.getElementById(id).addEventListener('click', () => dmod.emit(name)); }

/* Every character the application may send - a name of a network, a password: the font of the view has only the characters of the page and of its scripts */
const CHARS = ' !"#$%%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_abcdefghijklmnopqrstuvwxyz{|}~·…ĄĆĘŁŃÓŚŹŻąćęłńóśźż';

dmod.prop('page', 0);
dmod.onchange('page', () => {
    const k = dmod.get('page');
    for (let i = 0; i < pages.length; i++) {
        if (i === k) pages[i].classList.add('active'); else pages[i].classList.remove('active');
    }
});

/* the list of settings (LoRa says `No radio` when the system has none) */
dmod.prop('wifi.state', 'Not connected'); text('main-wifi', 'wifi.state');
dmod.prop('mesh.state', 'Off'); text('main-mesh', 'mesh.state');
tap('open-wifi', 'open.wifi'); tap('open-mesh', 'open.mesh');

/* Wi-Fi */
dmod.prop('wifi.on', 1); dmod.prop('wifi.status', 'Not connected'); dmod.prop('wifi.busy', 0);
const swOn = document.getElementById('sw-on'), swKnobOn = document.getElementById('sw-knob-on'), swKnobOff = document.getElementById('sw-knob-off');
dmod.onchange('wifi.on', () => { const on = dmod.get('wifi.on'); shown(swOn, on); shown(swKnobOn, on); shown(swKnobOff, !on); });
text('wifi-status', 'wifi.status');
const scanBusy = document.getElementById('scan-busy');
dmod.onchange('wifi.busy', () => shown(scanBusy, dmod.get('wifi.busy')));
tap('sw-box', 'wifi.toggle'); tap('scan', 'scan'); tap('wifi-back', 'back');

/* Hold the highlight through a quick tap so it is visible before the page changes. */
let wifiRowPending = 0;
%(wifi_rows)s

/* the password */
dmod.prop('pw.ssid', 'Home network'); text('pw-ssid', 'pw.ssid');
dmod.prop('pw.text', '|'); text('pw-text', 'pw.text');
dmod.prop('pw.hint', 'Type the password, Enter connects'); text('pw-hint', 'pw.hint');
/* The initial text reserves a label in the compiled view. The model clears it on startup. */
dmod.prop('pw.status', 'Connecting...'); text('pw-status', 'pw.status');
const pwStatus = document.getElementById('pw-status');
dmod.prop('pw.show', 0); dmod.prop('pw.busy', 0);
const pwShowT = document.getElementById('pw-show-t');
/* (the label is one text that changes: two texts, one of them hidden, are drawn both) */
dmod.onchange('pw.show', () => pwShowT.innerText = dmod.get('pw.show') ? 'Hide' : 'Show');
const pwConnect = document.getElementById('pw-connect');
dmod.onchange('pw.busy', () => {
    if (dmod.get('pw.busy')) {
        pwConnect.classList.add('connecting');
        pwStatus.classList.add('connecting');
    } else {
        pwConnect.classList.remove('connecting');
        pwStatus.classList.remove('connecting');
    }
});
tap('pw-show', 'pw.show'); tap('pw-connect', 'pw.connect'); tap('pw-back', 'back');

/* a network that is connected or kept */
dmod.prop('nt.ssid', 'Home network'); text('nt-ssid', 'nt.ssid');
dmod.prop('nt.state', 'Connected'); text('nt-state', 'nt.state');
dmod.prop('nt.saved', 0); dmod.prop('nt.connected', 0);
const ntForget = document.getElementById('nt-forget');
dmod.onchange('nt.saved', () => shown(ntForget, dmod.get('nt.saved')));
tap('nt-disconnect', 'nt.disconnect'); tap('nt-forget', 'nt.forget'); tap('nt-back', 'back');

/* LoRa (the mesh): the switch, the state, the region, the numbers, the name, the power */
dmod.prop('mesh.on', 0); dmod.prop('mesh.status', 'Listening'); dmod.prop('mesh.preset', 'EU/UK narrow'); dmod.prop('mesh.numbers', '');
dmod.prop('mesh.power', '14 dBm'); dmod.prop('mesh.name', 'DMOD node');
const mswOn = document.getElementById('msw-on'), mswKnobOn = document.getElementById('msw-knob-on'), mswKnobOff = document.getElementById('msw-knob-off');
dmod.onchange('mesh.on', () => { const on = dmod.get('mesh.on'); shown(mswOn, on); shown(mswKnobOn, on); shown(mswKnobOff, !on); });
text('mesh-status', 'mesh.status'); text('mesh-preset-v', 'mesh.preset'); text('mesh-numbers', 'mesh.numbers'); text('mesh-power-v', 'mesh.power'); text('mesh-name-v', 'mesh.name');
tap('msw-box', 'mesh.toggle'); tap('mesh-preset', 'mesh.preset'); tap('mesh-radio', 'mesh.radio'); tap('mesh-name', 'mesh.name');
tap('mesh-up', 'mesh.power.up'); tap('mesh-down', 'mesh.power.down'); tap('mesh-back', 'back');

/* the name of this node */
dmod.prop('mn.text', '|'); text('mn-text', 'mn.text'); dmod.prop('mn.status', ''); text('mn-status', 'mn.status');
tap('mn-save', 'mn.save'); tap('mn-back', 'back');

/* the numbers of the radio: each opens a list to choose from (nothing changes until an entry of the list is touched) */
dmod.prop('rd.freq', ''); dmod.prop('rd.bw', ''); dmod.prop('rd.sf', ''); dmod.prop('rd.cr', ''); dmod.prop('rd.ph', '');
text('rd-freq-v', 'rd.freq'); text('rd-bw-v', 'rd.bw'); text('rd-sf-v', 'rd.sf'); text('rd-cr-v', 'rd.cr'); text('rd-ph-v', 'rd.ph');
tap('rd-freq', 'mesh.rd.freq'); tap('rd-bw', 'mesh.rd.bw'); tap('rd-sf', 'mesh.rd.sf'); tap('rd-cr', 'mesh.rd.cr'); tap('rd-ph', 'mesh.rd.ph'); tap('rd-back', 'back');

/* a list to choose from */
dmod.prop('ch.title', 'Region'); text('ch-title', 'ch.title'); dmod.prop('ch.info', ''); text('ch-info', 'ch.info');
tap('ch-prev', 'ch.prev'); tap('ch-next', 'ch.next'); tap('ch-back', 'back');
%(choice_rows)s
</script>
</body></html>
'''

# The rows are written out, a few lines for each, at the top level of the script, with literal ids and names: the converter does not take a loop, a block or 'r' + i
WIFI_ROW = '''dmod.prop('r@.on', 0); dmod.prop('r@.ssid', 'Home network'); dmod.prop('r@.sub', 'WPA2, saved'); dmod.prop('r@.bars', 0);
dmod.prop('r@.lock', 0); dmod.prop('r@.cur', 0);
const row@ = document.getElementById('r@'), cur@ = document.getElementById('r@-cur'), lock@ = document.getElementById('r@-lock'), tick@ = document.getElementById('r@-tick');
const b1_@ = document.getElementById('r@-b1'), b2_@ = document.getElementById('r@-b2'), b3_@ = document.getElementById('r@-b3'), b4_@ = document.getElementById('r@-b4');
text('r@-ssid', 'r@.ssid'); text('r@-sub', 'r@.sub');
dmod.onchange('r@.bars', () => { const n = dmod.get('r@.bars'); shown(b1_@, n >= 1); shown(b2_@, n >= 2); shown(b3_@, n >= 3); shown(b4_@, n >= 4); });
const mark@ = () => { const c = dmod.get('r@.cur'); shown(cur@, c); shown(tick@, c); shown(lock@, dmod.get('r@.lock') && !c); };
dmod.onchange('r@.lock', mark@); dmod.onchange('r@.cur', mark@);
dmod.onchange('r@.on', () => shown(row@, dmod.get('r@.on')));
row@.addEventListener('click', () => {
    if (wifiRowPending || !dmod.get('r@.on')) return;
    wifiRowPending = 1;
    row@.classList.add('selected');
    setTimeout(() => {
        row@.classList.remove('selected');
        wifiRowPending = 0;
        if (dmod.get('page') === 1 && dmod.get('r@.on')) dmod.emit('row', @);
    }, 120);
});
'''
CHOICE_ROW = '''dmod.prop('ch@.on', 0); dmod.prop('ch@.text', '');
const chrow@ = document.getElementById('ch@');
text('ch@-t', 'ch@.text');
dmod.onchange('ch@.on', () => shown(chrow@, dmod.get('ch@.on')));
chrow@.addEventListener('click', () => dmod.emit('ch.row', @));
'''
SCRIPT_TEXT = SCRIPT % {'rows': ROWS, 'choice': CHOICE_ROWS,
                        'wifi_rows': ''.join(WIFI_ROW.replace('@', str(i)) for i in range(ROWS)),
                        'choice_rows': ''.join(CHOICE_ROW.replace('@', str(i)) for i in range(CHOICE_ROWS))}

w(SCRIPT_TEXT.strip())
print('\n'.join(out))
