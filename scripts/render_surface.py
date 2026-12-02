"""Draw the profile masthead using the European put in the options project."""

from math import erf, exp, floor, log, sqrt
from pathlib import Path

from widget_motion import CYCLE_SECONDS, HOLD, still_frame

ROOT = Path(__file__).resolve().parents[1]
SANS = "Arial, Helvetica, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, monospace"
SPOTS = (36, 48, 30)


def put(spot, years):
    strike, rate, volatility = 40, 0.06, 0.20
    if years == 0:
        return max(strike - spot, 0)
    sigma_t = volatility * sqrt(years)
    d1 = (log(spot / strike) + (rate + volatility**2 / 2) * years) / sigma_t
    d2 = d1 - sigma_t
    return (
        strike * exp(-rate * years) * (1 + erf(-d2 / sqrt(2))) / 2
        - spot * (1 + erf(-d1 / sqrt(2))) / 2
    )


def point(u, t, floor=False):
    height = 0 if floor else put(25 + 30 * u, t)
    return 17 + 296 * u + 91 * t, 145 + 35 * u - 65 * t - 5.25 * height


def path(points):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in points)


def scan_samples():
    """Reprice intermediate spots so the moving slice follows the curved surface."""
    count = len(SPOTS)
    samples = [(0.0, SPOTS[0])]
    for i, spot in enumerate(SPOTS):
        target = SPOTS[(i + 1) % count]
        samples.append(((i + HOLD) / count, spot))
        for step in range(1, 7):
            part = step / 6
            smooth = part**2 * (3 - 2 * part)
            samples.append(
                (
                    (i + HOLD + (1 - HOLD) * part) / count,
                    spot + (target - spot) * smooth,
                )
            )
    return samples


def quote_display(samples):
    """Show the model quote for the nearest whole-dollar spot on the scan."""
    updates = [(0.0, SPOTS[0])]
    for (t0, a), (t1, b) in zip(samples, samples[1:]):
        if a == b:
            continue
        step = 1 if b > a else -1
        for spot in range(updates[-1][1] + step, floor(b + 0.5) + step, step):
            crossing = (spot - step / 2 - a) / (b - a)
            updates.append((t0 + (t1 - t0) * crossing, spot))

    def quote(spot):
        return (
            f'<text x="10" y="33" class="plotlabel">${put(spot, 1):.2f}</text>'
            f'<text x="132" y="32" class="spotlabel" text-anchor="end">SPOT ${spot}</text>'
        )

    rows = []
    for spot in sorted({s for _, s in updates}):
        changes = [(0.0, int(spot == SPOTS[0]))]
        for t, s in updates[1:]:
            visible = int(spot == s)
            if changes[-1][1] != visible:
                changes.append((t, visible))
        changes.append((1.0, int(spot == SPOTS[0])))
        times = ";".join(f"{t:.7f}" for t, _ in changes)
        values = ";".join(str(v) for _, v in changes)
        rows.append(
            f'<g opacity="{changes[0][1]}">{quote(spot)}'
            f'<animate attributeName="opacity" calcMode="discrete" dur="{CYCLE_SECONDS}s" '
            f'repeatCount="indefinite" keyTimes="{times}" values="{values}"/></g>'
        )
    return (
        f'<g class="still">{quote(SPOTS[0])}</g><g class="moving">{"".join(rows)}</g>'
    )


def scanner():
    samples = scan_samples()
    key_times = ";".join(f"{time:.6f}" for time, _ in samples)

    def animated(tag, fixed, attributes):
        first = " ".join(f'{name}="{values[0]}"' for name, values in attributes.items())
        changes = "".join(
            f'<animate attributeName="{name}" dur="{CYCLE_SECONDS}s" repeatCount="indefinite" '
            f'keyTimes="{key_times}" values="{";".join(values)}"/>'
            for name, values in attributes.items()
        )
        return (
            f'<{tag} class="still" {fixed} {first}/>'
            f'<{tag} class="moving" {fixed} {first}>{changes}</{tag}>'
        )

    slices, curtains, xs, ys = [], [], [], []
    for _, spot in samples:
        u = (spot - 25) / 30
        top = [point(u, j / 12) for j in range(13)]
        slices.append(path(top))
        curtains.append(path(top + [point(u, 1, True), point(u, 0, True)]) + " Z")
        x, y = top[-1]
        xs.append(f"{x:.2f}")
        ys.append(f"{y:.2f}")
    return (
        animated(
            "path",
            'fill="#ffe2a8" fill-opacity=".29" stroke="#ffe0a2" stroke-width=".75"',
            {"d": curtains},
        )
        + animated(
            "path",
            'fill="none" stroke="#fff1bc" stroke-width="3.3" stroke-linecap="round"',
            {"d": slices},
        )
        + animated(
            "circle",
            'r="6" fill="#192b30" stroke="#fff1bc" stroke-width="2.3"',
            {"cx": xs, "cy": ys},
        )
        + '<g transform="translate(258 -1)"><rect width="142" height="43" rx="6" fill="#132329" stroke="#5b706c"/>'
        + '<text x="10" y="13" class="readkey">1-YEAR PUT</text>'
        + quote_display(samples)
        + "</g>"
    )


def mesh():
    rows = []
    for k in range(9):
        u = k / 8
        rows.append(f'<path d="{path([point(u, 0, True), point(u, 1, True)])}"/>')
    for k in range(6):
        t = k / 5
        rows.append(f'<path d="{path([point(0, t, True), point(1, t, True)])}"/>')
    grid = (
        '<g fill="none" stroke="#718884" stroke-opacity=".27" stroke-width=".65">'
        + "".join(rows)
        + "</g>"
    )
    us = [n / 40 for n in range(41)]
    times = [n / 28 for n in range(29)]
    outline = (
        [point(u, 0) for u in us]
        + [point(1, t) for t in times]
        + [point(u, 1) for u in reversed(us)]
        + [point(0, t) for t in reversed(times)]
    )
    surface = [f'<path d="{path(outline)} Z" fill="url(#skin)"/>']
    for t in times:
        surface.append(f'<path d="{path([point(u, t) for u in us])}"/>')
    curves = (
        '<g fill="none" stroke="url(#wire)" stroke-width="1.0" opacity=".91">'
        + "".join(surface[1:])
        + "</g>"
    )
    cross = "".join(f'<path d="{path([point(u, t) for t in times])}"/>' for u in us)
    ribs = (
        '<g fill="none" stroke="url(#wire)" stroke-width=".72" opacity=".59">'
        + cross
        + "</g>"
    )
    seam = path([point(0.5, t) for t in times])
    edge = path([point(u, 0) for u in us])
    return (
        grid
        + surface[0]
        + curves
        + ribs
        + f'<path d="{seam}" fill="none" stroke="#ffd19e" stroke-width="1.25"/>'
        + f'<path d="{edge}" fill="none" stroke="url(#wire)" stroke-width="1.8"/>'
        + scanner()
        + '<text x="12" y="160" class="axislabel">$25</text><text x="303" y="193" class="axislabel">$55</text>'
        + '<text x="132" y="185" class="axislabel">STOCK PRICE</text>'
        + '<text x="392" y="132" class="axislabel">1Y</text>'
    )


def masthead(compact):
    w, h = (420, 337) if compact else (900, 278)
    geometry = (
        "translate(17 125) scale(.91)" if compact else "translate(420 47) scale(1.02)"
    )
    bg = f'<rect width="{w}" height="{h}" rx="14" fill="url(#bg)"/><rect width="{w}" height="{h}" rx="14" fill="url(#dots)" opacity=".37"/>'
    if compact:
        identity = (
            '<text x="20" y="78" class="name" font-size="41.5" letter-spacing="-2.6">George <tspan fill="#ffb57d">Dharma</tspan></text>'
            '<text x="23" y="102" class="sub" font-size="15">Valuation, M&amp;A and market risk</text>'
        )
        mark = "translate(23 19) scale(.198)"
        top = '<text x="52" y="34" class="kicker">FINANCE RESEARCH</text>'
        caption = '<path d="M23 306h374" stroke="#40504f"/><text x="23" y="324" class="caption">EUROPEAN PUT</text><text x="397" y="324" class="caption" text-anchor="end">STRIKE $40 · VOL 20%</text>'
    else:
        identity = (
            '<text x="32" y="125" class="name" font-size="82" letter-spacing="-5.5">George</text>'
            '<text x="32" y="200" class="name" font-size="82" style="fill:#ffb57d" letter-spacing="-5.5">Dharma</text>'
            '<text x="37" y="239" class="sub" font-size="19">Valuation, M&amp;A and market risk</text>'
        )
        mark = "translate(37 25) scale(.23)"
        top = '<text x="72" y="42" class="kicker">FINANCE RESEARCH</text>'
        caption = (
            '<text x="447" y="32" class="caption">BLACK–SCHOLES</text>'
            '<text x="865" y="32" class="caption" text-anchor="end">EUROPEAN PUT</text>'
            '<path d="M447 246h418" stroke="#40504f"/>'
            '<text x="447" y="263" class="caption">STRIKE $40 · RATE 6%</text>'
            '<text x="865" y="263" class="caption" text-anchor="end">VOLATILITY 20%</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title description">
<title id="title">George Dharma · Finance research</title>
<desc id="description">European put value against stock price and time to expiry. The highlighted slice changes the stock price and shows the one-year put price. At $36 spot, $40 strike, 6% rate, zero dividends and 20% volatility, the put is $3.84.</desc>
<defs>
  <linearGradient id="bg" x2="1" y2=".64" gradientUnits="objectBoundingBox"><stop stop-color="#181a25"/><stop offset=".52" stop-color="#192a30"/><stop offset="1" stop-color="#132b2c"/></linearGradient>
  <linearGradient id="skin" gradientUnits="userSpaceOnUse" x1="20" x2="385" y1="50" y2="158"><stop stop-color="#654936"/><stop offset=".46" stop-color="#3b4947"/><stop offset="1" stop-color="#163f43"/></linearGradient>
  <linearGradient id="wire" gradientUnits="userSpaceOnUse" x1="20" x2="384" y1="60" y2="150"><stop stop-color="#ffc38d"/><stop offset=".40" stop-color="#c1b590"/><stop offset=".62" stop-color="#68c7ba"/><stop offset="1" stop-color="#71ece1"/></linearGradient>
  <pattern id="dots" width="13" height="13" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".65" fill="#668080"/></pattern>
</defs>
<style>
text{{font-family:{SANS}}}.name{{fill:#fff6e6;font-weight:700}}.sub{{fill:#d7e5df}}
.kicker,.caption,.axislabel,.plotlabel,.readkey,.spotlabel{{font-family:{MONO}}}
.kicker{{fill:#ffd0a7;font-size:11.5px;font-weight:600;letter-spacing:1.75px}}
.caption{{fill:#b5cbc7;font-size:10px;letter-spacing:.95px}}.axislabel{{fill:#a6c5bf;font-size:9px;letter-spacing:.5px}}.plotlabel{{fill:#ffe1ad;font-size:19px;font-weight:700}}
.readkey{{font-size:9px;letter-spacing:1px;fill:#b5cbc7}}.spotlabel{{font-size:10.5px;fill:#d7e5df}}
.moving{{display:none}}@media(prefers-reduced-motion:no-preference){{.still{{display:none}}.moving{{display:inline}}}}
</style>
{bg}
<path d="M0 0H68L0 28Z M73 0H100V67Z M100 72V100H32Z M0 33L27 100H0Z" fill="#ffbd89" transform="{mark}"/>
{top}{identity}<g transform="{geometry}">{mesh()}</g>{caption}
</svg>
'''


if __name__ == "__main__":
    for width, compact in [("wide", False), ("compact", True)]:
        graphic = masthead(compact)
        (ROOT / "widgets" / f"surface-{width}.svg").write_text(
            graphic, encoding="utf-8"
        )
        (ROOT / "widgets" / f"surface-{width}-still.svg").write_text(
            still_frame(graphic), encoding="utf-8"
        )
