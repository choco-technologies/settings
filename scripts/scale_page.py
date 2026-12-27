#!/usr/bin/env python3
"""Makes screens/800x1280 of screens/480x800: the same page with its pixels scaled - across by 800/480, down by 1280/800.

The rent of an application grows from 480x700 to 800x1120. Fonts, radii, shadows and everything else that has no direction take the
smaller factor; so do the rules of a square box (width equal to height) and the SVG icons, so that they stay round.
Run it from anywhere after a change of the 480x800 page.
"""
import pathlib
import re
import shutil

ACROSS = 800 / 480
DOWN = 1280 / 800
ROOT = pathlib.Path(__file__).resolve().parent.parent / "screens"
PX = re.compile(r"(-?\d*\.?\d+)px")
HORIZONTAL = {"width", "min-width", "max-width", "left", "right", "margin-left", "margin-right", "padding-left", "padding-right"}
VERTICAL = {"height", "min-height", "max-height", "top", "bottom", "margin-top", "margin-bottom", "padding-top", "padding-bottom",
            "line-height"}
SHORTHAND = {"inset", "padding", "margin"}
MAX_FONT = 127                      # the largest font of the views of dmod


def scale(value, factor):
    return PX.sub(lambda m: "%gpx" % round(float(m.group(1)) * factor), value)


def declaration(name, value, square):
    if name in ("font-size", "font"):
        return PX.sub(lambda m: "%gpx" % min(round(float(m.group(1)) * DOWN), MAX_FONT), value)
    if square:
        return scale(value, DOWN)
    if name in HORIZONTAL:
        return scale(value, ACROSS)
    if name in VERTICAL:
        return scale(value, DOWN)
    if name in SHORTHAND:
        parts = value.split()
        axes = {1: [DOWN], 2: [DOWN, ACROSS], 3: [DOWN, ACROSS, DOWN], 4: [DOWN, ACROSS, DOWN, ACROSS]}[len(parts)]
        return " ".join(scale(part, factor) for part, factor in zip(parts, axes))
    return scale(value, DOWN)


def declarations(body):
    pairs = [item.split(":", 1) for item in body.split(";")]
    values = {p[0].strip(): p[1].strip() for p in pairs if len(p) == 2}
    square = "width" in values and values.get("width") == values.get("height") and values["width"].endswith("px")
    return ";".join(p[0] + ":" + declaration(p[0].strip(), p[1], square) if len(p) == 2 and "url(" not in p[1] else ":".join(p)
                    for p in pairs)


def stylesheet(css):
    return re.sub(r"\{([^{}]*)\}", lambda m: "{" + declarations(m.group(1)) + "}", css)


def icon(tag):
    return re.sub(r' (width|height)="(\d+)"', lambda m: ' %s="%d"' % (m.group(1), round(int(m.group(2)) * DOWN)), tag)


def main():
    source = ROOT / "480x800"
    target = ROOT / "800x1280"
    target.mkdir(exist_ok=True)
    page = (source / "index.html").read_text()
    page = re.sub(r"(<style>)(.*?)(</style>)", lambda m: m.group(1) + stylesheet(m.group(2)) + m.group(3), page, flags=re.S)
    page = re.sub(r'style="([^"]*)"', lambda m: 'style="' + declarations(m.group(1)) + '"', page)
    page = re.sub(r"<svg [^>]*>", lambda m: icon(m.group(0)), page)
    (target / "index.html").write_text(page)
    ini = (source / "index.html.ini").read_text().replace("480 x 700", "800 x 1120").replace("480x700", "800x1120")
    (target / "index.html.ini").write_text(ini)
    for extra in source.iterdir():
        if extra.name not in ("index.html", "index.html.ini"):
            shutil.copyfile(extra, target / extra.name)


if __name__ == "__main__":
    main()
