# The graphical interface of settings

`settings` is an application of the launcher: it has a **page** (its view), an **icon**, and it runs in the part of the screen that its
owner gives it - or on a whole display.

| What | Where |
|------|-------|
| the page of the 1-bit e-paper (240 x 275, the rent of phoneui on the T-Deck Pro): HTML, CSS and JavaScript, laid out as a browser does | `views/epaper-240x320/settings.html` (+ `.ini`: the view's name, the element it is made of, the size it is laid out for) |
| the page of the 480x800 colour screen (480 x 700, the rent of phoneui; the on-screen keyboard takes the strip under it) | `screens/480x800/index.html` (+ `.ini`) - generated: `python3 scripts/gen_page.py > screens/480x800/index.html` |
| the page in a browser (what the application would do) | `views/epaper-240x320/dmod.js`, `assets/dmod.js` (`dmod.set()` plays the application) |
| the fonts | the page's own (`@font-face` with a `.ttf` next to the page, or in `assets/fonts/`): Inter, as the phone's |
| the icon (a default one; another for a kind of screen is `icons/<screen>/icon.svg`) | `icons/` |
| the application: claims the display or the rent, sets properties, takes events | `src/settings.c` |

## The build

Nothing of the conversion is in this repository: dmod does it (`DMOD_ASSETS_PATHS`, see "Pages" in dmod's `scripts/CMakeLists.txt`).
When CMake configures, the converter `todmvs` (downloaded with `dmf-get`, with `dmvs_html` and `dmvs_js`) turns the page into a view with the
fonts and images it draws, and at the build they become `settings.dmv`, `.dmvf` and `.dmvi` of `build/views/`; the icon becomes `icon.dmvi`
(`DMOD_ICON_PATH`). The `.dmr` puts them into the package (`views=`, `icon=`); the system installs the icon where the launcher lists applications.

A page for several kinds of screens: one directory of the page for each, named after the screen and ending in its size
(`views/epaper-240x320/settings.html`, `screens/480x800/index.html`), and `set(DMOD_ASSETS_SCREENS epaper-240x320 480x800)` in `CMakeLists.txt`.
The same application and the same contract (docs/contract.md) serve both: only the look is the page's. The `.dmr` has a `views=` and the `icon=`
entries for every screen, and the system installs the ones of the screen of the board (`dmf-get --screen`, `settings @screen 480x800`).

### The colour page (480x800)

Glass cards on the wall of phoneui (the same gradient), Inter, a switch, the bars of the signal, round buttons. The converter has no scripts that
build elements, so the lists are written out (`scripts/gen_page.py` - the rows of the networks, the list to choose from): change the layout in the
script, not in the generated page. What the page must keep to (the limits of the converter, phoneui's docs/design-epaper.md): what changes is laid
out and hidden with opacity (`.hidden`), not with `display:none`; the markup is the state of the initial value of the property (a value that does not
change is no event); a text that changes has a sample text and a fixed width.

The pages that have a text field (the password, the name of the node) are placed in the top 400 px: the application asks its owner for the
on-screen keyboard there (`libdmview_rent_request_text()`, `settings_wants_text()` in the model), phoneui rents the strip under it. A device that
has keys of its own (the T-Deck Pro) has no keyboard module, so nothing is shown.

## The page and the application

They talk through the channel of the claim - the names are the contract:

- `dmod.prop('taps', 'taps: 0')` in the page is a property that the application sets with `libdmview_prop_set_string(claim, "taps", ...)`;
  `dmod.onchange('taps', fn)` runs when it changes.
- `dmod.emit('tap')` in the page is an event that the application takes with `libdmview_wait_event()`.
- With a font of the page's own (not the fonts of dmview), every character that the application may send must be in the page or its scripts: the view has only those.

Open the page in a browser to design it: `dmod.js` plays the application (`dmod.set(name, value)` in the console).
