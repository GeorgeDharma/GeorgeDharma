"""Synchronise SVG chart highlights and their readouts without JavaScript."""

from xml.etree import ElementTree as ET

CYCLE_SECONDS = 12
HOLD = 0.76
SVG = "http://www.w3.org/2000/svg"


def still_frame(svg):
    """Make a complete first frame for browsers that isolate SVG image media queries."""
    ET.register_namespace("", SVG)
    root = ET.fromstring(svg)
    for parent in root.iter():
        for child in list(parent):
            classes = set(child.get("class", "").split())
            other_case = (
                bool(classes & {"case", "readout"}) and "phase-0" not in classes
            )
            if other_case or "moving" in classes or child.tag == f"{{{SVG}}}animate":
                parent.remove(child)
    style = ET.SubElement(root, f"{{{SVG}}}style")
    style.text = ":root *{animation:none!important}.still{display:inline!important}"
    return ET.tostring(root, encoding="unicode") + "\n"


def scene(index, body, readout=False):
    kind = "readout" if readout else "case"
    return f'<g class="{kind} phase-{index}">{body}</g>'


def scene_styles(count):
    step = 100 / count
    offsets = "".join(
        f".phase-{i}{{--delay:{-((count - i) % count) * CYCLE_SECONDS / count:g}s;--readout:readout-{i}}}"
        for i in range(count)
    )
    readouts = []
    for i in range(count):
        on, off = step * i, step * (i + 1)
        initial = "" if i == 0 else "0%{opacity:0}"
        readouts.append(
            f"@keyframes readout-{i}{{{initial}{on:.4f}%{{opacity:1}}{off:.4f}%{{opacity:0}}}}"
        )
    return f"""
.case,.readout{{opacity:0}}.case.phase-0,.readout.phase-0{{opacity:1}}
{offsets}
@media(prefers-reduced-motion:no-preference){{
  .case{{animation:case-view {CYCLE_SECONDS}s linear infinite;animation-delay:var(--delay)}}
  .readout{{animation:var(--readout) {CYCLE_SECONDS}s steps(1,end) infinite}}
  .trace{{animation:trace {CYCLE_SECONDS}s ease-out infinite;animation-delay:var(--delay)}}
  @keyframes case-view{{0%,{step * 0.68:.4f}%{{opacity:1}}{step * HOLD:.4f}%,99.999%{{opacity:0}}100%{{opacity:1}}}}
  {"".join(readouts)}
  @keyframes trace{{0%{{transform:scaleX(0)}}{step * 0.30:.4f}%,100%{{transform:scaleX(1)}}}}
}}
"""


def focus_band(positions, width, height):
    """Glide the background between observations. Only actual observations get labels."""
    frames = []
    count = len(positions)
    for i, (x, y) in enumerate(positions):
        frames.append(
            f"{100 * i / count:.4f}%,{100 * (i + HOLD) / count:.4f}%"
            f"{{transform:translate({x:.2f}px,{y:.2f}px)}}"
        )
    x, y = positions[0]
    return (
        f"<style>.focus-band{{transform:translate({x:.2f}px,{y:.2f}px)}}"
        f"@media(prefers-reduced-motion:no-preference){{.focus-band{{animation:focus {CYCLE_SECONDS}s ease-in-out infinite}}"
        f"@keyframes focus{{{''.join(frames)}100%{{transform:translate({x:.2f}px,{y:.2f}px)}}}}}}</style>"
        f'<rect class="focus-band" width="{width}" height="{height}" rx="4" fill="var(--accent)" opacity=".15"/>'
    )
