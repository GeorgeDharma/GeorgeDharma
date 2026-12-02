"""Rebuild the profile's research widgets from the three public project outputs."""

import csv
import io
import math
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

from widget_motion import focus_band, scene, scene_styles, still_frame

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "https://github.com/GeorgeDharma/"
RAW = "https://raw.githubusercontent.com/GeorgeDharma/"
SOURCES = {
    "rates": ("interest-rate-curves-and-swap-hedging", "budget_summary.csv"),
    "options": ("options-pricing-and-hedging", "band_summary.csv"),
    "momentum": ("industry-momentum-and-portfolio-selection", "allocation_summary.csv"),
}
THEMES = {
    "rates": ("#08786d", "#73dfc7"),
    "options": ("#9f4d24", "#ffba88"),
    "momentum": ("#6949a0", "#c5a5ff"),
}


def load_rows(repo, filename):
    request = Request(
        f"{RAW}{repo}/main/outputs/{filename}",
        headers={"User-Agent": "GeorgeDharma-profile-widgets"},
    )
    with urlopen(request, timeout=30) as response:
        return list(csv.DictReader(io.StringIO(response.read().decode("utf-8-sig"))))


def number(row, field):
    result = float(row[field])
    if not math.isfinite(result):
        raise ValueError(f"{field} must be finite")
    return result


def unique(rows, key, value):
    matches = [row for row in rows if row[key] == value]
    if len(matches) != 1:
        raise ValueError(f"Expected one row for {key}={value}, received {len(matches)}")
    return matches[0]


def txt(x, y, words, css="small", anchor="start"):
    return f'<text x="{x:.2f}" y="{y:.2f}" class="{css}" text-anchor="{anchor}">{escape(str(words))}</text>'


def line(x1, y1, x2, y2, css):
    return (
        f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="{css}"/>'
    )


def circle(x, y, r, css):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" class="{css}"/>'


def signed(value, prefix="", decimals=0):
    return ("+" if value >= 0 else "−") + prefix + f"{abs(value):.{decimals}f}"


def rates_widget(rows):
    selected = sorted(
        (r for r in rows if r["budget_m"]), key=lambda r: number(r, "budget_m")
    )
    sample = next(r for r in selected if number(r, "budget_m") == 20)
    held = number(sample, "other_worst_loss") / 1000
    fitted = number(sample, "fit_worst_loss") / 1000
    cap = max(number(r, "budget_m") for r in selected)
    top = (
        math.ceil(
            max(
                number(r, k)
                for r in selected
                for k in ("fit_worst_loss", "other_worst_loss")
            )
            / 100000
        )
        * 100
    )
    x = lambda budget: 29 + 237 * budget / cap
    y = lambda euros: 75 - 51 * euros / (top * 1000)
    g = [
        txt(0, 10, "Worst loss (€k)", "chart-title"),
        line(119, 7, 136, 7, "primary"),
        txt(141, 10, "6 design", "tick"),
        line(212, 7, 229, 7, "secondary"),
        txt(234, 10, "4 further", "tick"),
    ]
    for level in (0, top // 2, top):
        yy = y(level * 1000)
        g += [line(28, yy, 270, yy, "grid"), txt(22, yy + 3, level, "tick", "end")]
    # Start on the study's €20m example, then visit the other tested budgets.
    start = selected.index(sample)
    cycle = selected[start:] + selected[:start]
    g += [focus_band([(x(number(r, "budget_m")) - 8, 20) for r in cycle], 16, 57)]
    for r in selected:
        b = number(r, "budget_m")
        g += [txt(x(b), 89, f"{b:g}", "tick", "middle")]
    g += [txt(294, 89, "€m", "tick", "end")]
    for field, css in [
        ("fit_worst_loss", "primary"),
        ("other_worst_loss", "secondary"),
    ]:
        points = [(x(number(r, "budget_m")), y(number(r, field))) for r in selected]
        path = " ".join(f"{xp:.2f},{yp:.2f}" for xp, yp in points)
        g += [f'<polyline points="{path}" class="{css}"/>']
        for r, (xp, yp) in zip(selected, points):
            g += [
                circle(
                    xp,
                    yp,
                    2.0,
                    "dot" if css == "primary" else "other-dot",
                )
            ]
    readouts = []
    for idx, row in enumerate(cycle):
        budget = number(row, "budget_m")
        xx = x(budget)
        fitted_y = y(number(row, "fit_worst_loss"))
        further_y = y(number(row, "other_worst_loss"))
        g.append(
            scene(
                idx,
                line(xx, 21, xx, 75, "crosshair")
                + circle(xx, fitted_y, 4.1, "selected-dot")
                + circle(xx, further_y, 4.1, "selected-ring"),
            )
        )
        loss = number(row, "other_worst_loss") / 1000
        readouts.append(
            (
                f"€{loss:,.0f}k",
                "Worst loss on 4 further shocks",
                f"€{budget:g}m hedge cap",
                f"4 further shocks · €{budget:g}m cap",
            )
        )
    summary = f"At a €20m hedge cap, the worst loss was €{fitted:.0f}k on six design shocks and €{held:.0f}k on four further shocks."
    return {
        "name": "Swap hedging",
        "sector": "Fixed income",
        "method": "Hedge budget vs. stress loss",
        "chart": "".join(g),
        "readouts": readouts,
        "summary": summary,
    }


def options_widget(rows):
    base = [r for r in rows if r["case"] == "Base"]
    policies = [
        ("Daily", "Daily"),
        ("2.5-point band", "2.5 pt"),
        ("5-point band", "5 pt"),
        ("10-point band", "10 pt"),
    ]
    selected = [(name, unique(base, "policy", key)) for key, name in policies]
    daily, band = selected[0][1], selected[1][1]
    cost = number(band, "cash_cost") - number(daily, "cash_cost")
    tail = number(daily, "tail_mean") - number(band, "tail_mean")
    top = max(number(r, "trade_count") for _, r in selected)
    g = [txt(0, 10, "Average trades per simulated path", "chart-title")]
    cycle = [1, 2, 3, 0]
    g.append(focus_band([(-3, 18 + 18 * i) for i in cycle], 281, 16))
    for idx, (name, row) in enumerate(selected):
        value = number(row, "trade_count")
        yy = 26 + 18 * idx
        end = 50 + 177 * value / top
        g += [
            txt(0, yy + 3.5, name, "tick"),
            line(50, yy, 227, yy, "track"),
            line(50, yy, end, yy, "bar-other"),
            txt(269, yy + 4, f"{value:.0f}", "chart-num", "end"),
        ]
    readouts = []
    for phase, idx in enumerate(cycle):
        name, row = selected[idx]
        yy = 26 + 18 * idx
        length = 177 * number(row, "trade_count") / top
        g.append(
            scene(
                phase,
                f'<g transform="translate(50 {yy})"><g class="trace">'
                + line(0, 0, length, 0, "bar-main")
                + circle(length, 0, 3.5, "dot")
                + "</g></g>",
            )
        )
        change = number(row, "cash_cost") - number(daily, "cash_cost")
        rule = (
            "Daily rule (baseline)"
            if idx == 0
            else f"{name.split()[0]}-point rule vs. daily"
        )
        phone = "daily rule · baseline" if idx == 0 else f"{name} vs. daily · cost/path"
        readouts.append(
            (
                signed(change, "$") if idx else "$0",
                "Trading cost change per path",
                rule,
                phone,
            )
        )
    summary = (
        f"Daily hedging averaged {number(daily, 'trade_count'):.0f} trades per path, against {number(band, 'trade_count'):.0f} for the 2.5-point delta rule. "
        f"The rule changed average trading cost by {signed(cost, '$')} and the mean loss in the worst 5% of paths by {signed(tail, '$')}."
    )
    return {
        "name": "Delta hedging",
        "sector": "Equity derivatives",
        "method": "Rebalancing a European put",
        "chart": "".join(g),
        "readouts": readouts,
        "summary": summary,
    }


def momentum_widget(rows):
    investments = sorted(
        (r for r in rows if number(r, "sleeve_weight") > 0),
        key=lambda r: number(r, "sleeve_weight"),
    )
    sample = next(r for r in investments if number(r, "sleeve_weight") == 0.25)
    low = math.floor(min(0, *(number(r, "block_low") * 100 for r in investments)))
    high = math.ceil(max(0, *(number(r, "block_high") * 100 for r in investments)))
    x = lambda pp: 44 + 220 * (pp - low) / (high - low)
    g = [
        txt(0, 10, "Active return · 95% intervals (pp)", "chart-title"),
        line(x(0), 19, x(0), 73, "guide"),
    ]
    ys = [
        25 + idx * 42 / max(1, len(investments) - 1) for idx in range(len(investments))
    ]
    start = investments.index(sample)
    cycle = list(range(start, len(investments))) + list(range(start))
    g.append(focus_band([(-3, ys[i] - 7) for i in cycle], 281, 15))
    readouts = []
    for phase, idx in enumerate(cycle):
        r, yy = investments[idx], ys[idx]
        weight = number(r, "sleeve_weight")
        left, right = x(number(r, "block_low") * 100), x(number(r, "block_high") * 100)
        mid = x(number(r, "active_arithmetic") * 100)
        g += [
            txt(0, yy + 3.5, f"{weight:.0%}", "tick"),
            line(left, yy, right, yy, "interval"),
            line(left, yy - 3, left, yy + 3, "interval"),
            line(right, yy - 3, right, yy + 3, "interval"),
            circle(mid, yy, 3.3, "neutral-dot"),
            scene(
                phase,
                f'<g transform="translate({mid:.2f} {yy:.2f})"><g class="trace">'
                + line(left - mid, 0, right - mid, 0, "whisker")
                + line(left - mid, -4.5, left - mid, 4.5, "whisker")
                + line(right - mid, -4.5, right - mid, 4.5, "whisker")
                + "</g></g>"
                + circle(mid, yy, 4.4, "selected-dot"),
            ),
        ]
        readouts.append(
            (
                f"{number(r, 'tracking_error'):.2%}",
                "Annual tracking error",
                f"{weight:.0%} momentum allocation",
                f"tracking error · {weight:.0%} tilt",
            )
        )
    for val in sorted({low, 0, high}):
        g += [txt(x(val), 87, f"{val:g}".replace("-", "−"), "tick", "middle")]
    te = number(sample, "tracking_error")
    summary = (
        f"At a 25% allocation to momentum, annual tracking error was {te:.2%}. "
        f"The 95% interval for annual active return was {signed(100 * number(sample, 'block_low'), decimals=2)} to {signed(100 * number(sample, 'block_high'), decimals=2)} percentage points."
    )
    return {
        "name": "Industry momentum",
        "sector": "Portfolio selection",
        "method": "Sizing a tilt to recent winners",
        "chart": "".join(g),
        "readouts": readouts,
        "summary": summary,
    }


def widget(key, data, compact):
    accent, accent_dark = THEMES[key]
    w, h = (380, 182) if compact else (900, 122)
    # Each raw SVG can also be viewed separately and responds to the reader's theme.
    css = f"""
    svg{{--bg:#f7f8f6;--ink:#172a2f;--muted:#485b62;--grid:#cfdbda;--soft:#aab9ba;--aux:#586b79;--accent:{accent}}}
    @media(prefers-color-scheme:dark){{svg{{--bg:#18222c;--ink:#f3f5ef;--muted:#b4c6c9;--grid:#394951;--soft:#687c84;--aux:#adbec9;--accent:{accent_dark}}}}}
    text{{font-family:Arial,Helvetica,sans-serif;fill:var(--ink)}}.back{{fill:var(--bg)}}
    .sector,.metric,.tick,.chart-num{{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}}
    .sector{{font-size:11.5px;font-weight:700;letter-spacing:1px;fill:var(--accent)}}
    .title{{font-size:27px;font-weight:700;letter-spacing:-.8px}}.title-m{{font-size:24px;font-weight:700;letter-spacing:-.7px}}
    .method,.small{{font-size:14px;fill:var(--muted)}}.mini{{font-size:11.5px;fill:var(--muted)}}
    .metric{{font-size:30px;font-weight:700;letter-spacing:-1.3px;fill:var(--accent)}}.metric-m{{font-size:24px;font-weight:700;fill:var(--accent)}}
    .chart-title{{font-size:11.9px;fill:var(--ink);font-weight:600}}.tick{{font-size:10px;fill:var(--muted)}}.chart-num{{font-size:12px;fill:var(--ink)}}
    .grid,.track,.guide{{stroke:var(--grid);stroke-width:1}}.track{{stroke-width:3}}
    .guide{{stroke:var(--soft);stroke-dasharray:2 3}}.primary,.secondary,.interval{{fill:none;stroke-width:1.9;stroke-linejoin:round}}
    .primary,.bar-main{{stroke:var(--accent)}}.secondary{{stroke:var(--aux);stroke-dasharray:4 3}}
    .interval,.bar-other{{stroke:var(--aux)}}.bar-main,.bar-other{{stroke-width:6;stroke-linecap:round}}
    .dot{{fill:var(--accent)}}.other-dot{{fill:var(--bg);stroke:var(--aux);stroke-width:1.4}}.neutral-dot{{fill:var(--aux)}}
    .crosshair{{stroke:var(--accent);stroke-dasharray:2 2;stroke-width:1.2}}
    .selected-dot{{fill:var(--accent);stroke:var(--bg);stroke-width:1.2}}
    .selected-ring{{fill:var(--bg);stroke:var(--accent);stroke-width:2}}
    .whisker{{stroke:var(--accent);stroke-width:2.7;stroke-linecap:round}}
    """
    css += scene_styles(len(data["readouts"]))
    readouts = []
    for i, (metric, label, context, phone) in enumerate(data["readouts"]):
        if compact:
            content = txt(361, 47, metric, "metric-m", "end") + txt(
                361, 65, phone, "mini", "end"
            )
        else:
            content = (
                txt(651, 55, metric, "metric")
                + txt(652, 79, label, "small")
                + txt(652, 100, context, "small")
            )
        readouts.append(scene(i, content, readout=True))
    if compact:
        labels = txt(17, 24, data["sector"].upper(), "sector") + txt(
            17, 54, data["name"], "title-m"
        )
        position = "translate(18 76) scale(1.13)"
        dividers = line(17, 71, 362, 71, "grid")
        arrow_x, arrow_y = 357, 16
    else:
        labels = (
            txt(22, 29, data["sector"].upper(), "sector")
            + txt(22, 68, data["name"], "title")
            + txt(22, 96, data["method"], "method")
        )
        position = "translate(307 13) scale(1.07)"
        dividers = line(283, 20, 283, 103, "grid") + line(632, 20, 632, 103, "grid")
        arrow_x, arrow_y = 872, 20
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">{escape(data["name"])}</title><desc id="d">{escape(data["summary"])}</desc>
<style>{css}</style><rect class="back" width="{w}" height="{h}" rx="7"/>
<path d="M1 12v{h - 24}" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
{labels}{"".join(readouts)}{dividers}<g transform="{position}">{data["chart"]}</g>
<path d="M{arrow_x - 5} {arrow_y + 5}l8 -8m-7 0h7v7" fill="none" stroke="var(--accent)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''


def budget_choices(rows, outputs):
    caps = sorted(
        (r for r in rows if r["budget_m"]), key=lambda r: number(r, "budget_m")
    )
    upper = (
        math.ceil(
            max(
                number(r, k)
                for r in caps
                for k in ("fit_worst_loss", "other_worst_loss")
            )
            / 100000
        )
        * 100
    )
    controls = [
        "<details>\n<summary><strong>Try the swap hedge</strong> · Pick a budget</summary>",
        "Open two budgets to compare the worst losses after trading costs. The hedge was fitted to six shocks and tested on four more. Each readout uses the same scale.",
    ]
    for row in caps:
        cap = number(row, "budget_m")
        one = number(row, "fit_worst_loss") / 1000
        two = number(row, "other_worst_loss") / 1000
        description = f"€{cap:g}m cap. Worst loss across six design shocks: €{one:.0f}k. Worst loss across four further shocks: €{two:.0f}k."
        name = f"budget-{cap:g}m.svg"
        marks = []
        for label, amount, y, colour in [
            ("Six design shocks", one, 23, "var(--design)"),
            ("Four further shocks", two, 53, "var(--test)"),
        ]:
            end = 133 + 160 * amount / upper
            marks += [
                f'<text x="8" y="{y + 4}">{label}</text>',
                f'<path d="M133 {y}h160" stroke="var(--track)" stroke-width="5"/>',
                f'<path d="M133 {y}H{end:.2f}" stroke="{colour}" stroke-width="7"/>',
                f'<circle cx="{end:.2f}" cy="{y}" r="3.5" fill="{colour}"/>',
                f'<text x="370" y="{y + 5}" font-weight="700" text-anchor="end">€{amount:.0f}k</text>',
            ]
        outputs[
            ROOT / "widgets" / name
        ] = f"""<svg xmlns="http://www.w3.org/2000/svg" width="380" height="74" viewBox="0 0 380 74" role="img" aria-labelledby="t d">
<title id="t">€{cap:g}m hedge cap</title><desc id="d">{escape(description)}</desc>
<style>svg{{--fg:#20393d;--design:#08786d;--test:#536979;--track:#dae3e1}}@media(prefers-color-scheme:dark){{svg{{--fg:#e4eeeb;--design:#73dfc7;--test:#b0c5d6;--track:#374854}}}}text{{fill:var(--fg);font:14px Arial,Helvetica,sans-serif}}path{{stroke-linecap:round}}</style>
{"".join(marks)}</svg>
"""
        controls.append(
            f'<details>\n<summary>€{cap:g}m hedge cap</summary>\n\n<p><img src="./widgets/{name}" width="380" alt="{escape(description, quote=True)}"></p>\n\n</details>'
        )
    controls += [
        "[Open the full swap model ↗](" + PROFILE + SOURCES["rates"][0] + ")",
        "</details>",
    ]
    return "\n\n".join(controls)


def build(rows):
    outputs = {}
    readouts = []
    table = []
    for key, draw in [
        ("rates", rates_widget),
        ("options", options_widget),
        ("momentum", momentum_widget),
    ]:
        data = draw(rows[key])
        repo = PROFILE + SOURCES[key][0]
        for size in ("wide", "compact"):
            graphic = widget(key, data, size == "compact")
            outputs[ROOT / "widgets" / f"{key}-{size}.svg"] = graphic
            outputs[ROOT / "widgets" / f"{key}-{size}-still.svg"] = still_frame(graphic)
        alt = escape(
            f"{data['name']}. {data['summary']} Open the Python project.", quote=True
        )
        readouts.append(f'''<p><a href="{repo}"><picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 930px)" srcset="{RAW}GeorgeDharma/main/widgets/{key}-compact-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="{RAW}GeorgeDharma/main/widgets/{key}-wide-still.svg">
  <source media="(max-width: 930px)" srcset="{RAW}GeorgeDharma/main/widgets/{key}-compact.svg">
  <img src="./widgets/{key}-wide.svg" width="100%" alt="{alt}">
</picture></a></p>''')
        table.append(f"| [{data['name']}]({repo}) | {data['summary']} |")
    readouts.append(budget_choices(rows["rates"], outputs))
    readouts.append(
        "<details>\n<summary>Read the chart figures as text</summary>\n\n| Python project | Result |\n| --- | --- |\n"
        + "\n".join(table)
        + "\n\n</details>"
    )
    before_marker = "<!-- research:begin -->"
    after_marker = "<!-- research:end -->"
    readme = ROOT / "README.md"
    original = readme.read_text(encoding="utf-8")
    if original.count(before_marker) != 1 or original.count(after_marker) != 1:
        raise ValueError("The README must contain exactly one research section")
    before, section = original.split(before_marker)
    _, after = section.split(after_marker)
    outputs[readme] = (
        before
        + before_marker
        + "\n\n"
        + "\n\n".join(readouts)
        + "\n\n"
        + after_marker
        + after
    )
    return outputs


if __name__ == "__main__":
    source_rows = {key: load_rows(*source) for key, source in SOURCES.items()}
    # All source data and both sizes render successfully before replacing any output.
    for file, body in build(source_rows).items():
        file.write_text(body, encoding="utf-8")
