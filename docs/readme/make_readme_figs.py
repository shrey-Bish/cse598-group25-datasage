"""Write the animated SVG figures used in the README, in the poster's spreadsheet style.

    python docs/readme/make_readme_figs.py

Writes banner.svg, workflow.svg and results.svg next to this file. The numbers in results.svg are the
ones in the README's results table (eval/results/, docs/final/findings_scale_and_ablations.md).
Every animation ends on the final state, so with reduced motion the figures show the end result.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Poster colors (docs/final/poster/poster.html, converted from oklch to hex)
INK, MUTED, GRID, LINE, HEAD = "#12171b", "#4f565e", "#b9bec4", "#caced3", "#e8ebef"
GREEN, GREEN_SOFT, GREEN_MID = "#006925", "#dcf7e1", "#b2e7bc"
RED, AMBER, AMBER_SOFT, GRAY_BAR = "#af2b25", "#723f00", "#ffecc9", "#8a9198"
SANS = "'IBM Plex Sans','Helvetica Neue',Arial,sans-serif"
COND = "'IBM Plex Sans Condensed','Arial Narrow','Helvetica Neue',Arial,sans-serif"
MONO = "'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

BASE_CSS = f"""
text {{ font-family: {SANS}; }}
.mono {{ font-family: {MONO}; }}
.cond {{ font-family: {COND}; }}
.muted {{ fill: {MUTED}; }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, css, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(title)}">\n<title>{esc(title)}</title>\n'
            f'<style>{BASE_CSS}{css}</style>\n{body}\n</svg>\n')


# ---------------------------------------------------------------- banner
def banner():
    W, H = 960, 330
    css = f"""
.type {{ animation: type 12s steps(60, end) infinite; }}
@keyframes type {{ 0% {{ width: 0; }} 22%, 100% {{ width: 760px; }} }}
.caret {{ animation: blink 1s step-end infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
/* each flagged cell: amber while flagged, green once fixed (base state = fixed) */
.fixA {{ animation: fixA 12s infinite; }}
@keyframes fixA {{ 0%, 30% {{ fill: {AMBER_SOFT}; }} 34%, 100% {{ fill: {GREEN_SOFT}; }} }}
.oldA {{ opacity: 0; animation: old 12s infinite; }}
.newA {{ animation: new 12s infinite; }}
@keyframes old {{ 0%, 30% {{ opacity: 1; }} 34%, 100% {{ opacity: 0; }} }}
@keyframes new {{ 0%, 30% {{ opacity: 0; }} 34%, 100% {{ opacity: 1; }} }}
.ask1 {{ opacity: 0; animation: ask1 12s infinite; }}
@keyframes ask1 {{ 0%, 38% {{ opacity: 0; }} 41%, 52% {{ opacity: 1; }} 55%, 100% {{ opacity: 0; }} }}
.row1 {{ opacity: .28; animation: row1 12s infinite; }}
@keyframes row1 {{ 0%, 53% {{ opacity: 1; }} 58%, 100% {{ opacity: .28; }} }}
.strike1 {{ animation: strike1 12s infinite; }}
@keyframes strike1 {{ 0%, 53% {{ opacity: 0; }} 56%, 100% {{ opacity: 1; }} }}
.ask2 {{ opacity: 0; animation: ask2 12s infinite; }}
@keyframes ask2 {{ 0%, 60% {{ opacity: 0; }} 63%, 74% {{ opacity: 1; }} 77%, 100% {{ opacity: 0; }} }}
.row2 {{ opacity: .28; animation: row2 12s infinite; }}
@keyframes row2 {{ 0%, 75% {{ opacity: 1; }} 80%, 100% {{ opacity: .28; }} }}
.strike2 {{ animation: strike2 12s infinite; }}
@keyframes strike2 {{ 0%, 75% {{ opacity: 0; }} 78%, 100% {{ opacity: 1; }} }}
.answer {{ animation: answer 12s infinite; }}
@keyframes answer {{ 0%, 82% {{ opacity: 0; transform: translateY(6px); }} 87%, 100% {{ opacity: 1; transform: none; }} }}
"""
    b = []
    # window
    b.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="#fff" stroke="{GRID}"/>')
    # formula bar
    b.append(f'<rect x="1" y="1" width="{W-2}" height="40" rx="10" fill="{HEAD}"/>'
             f'<rect x="1" y="30" width="{W-2}" height="11" fill="{HEAD}"/>'
             f'<line x1="1" y1="41" x2="{W-1}" y2="41" stroke="{GRID}"/>')
    b.append(f'<rect x="12" y="9" width="44" height="23" rx="3" fill="#fff" stroke="{GRID}"/>'
             f'<text x="34" y="25" text-anchor="middle" class="mono" font-size="13">A1</text>'
             f'<text x="72" y="26" class="mono muted" font-size="14" font-style="italic">fx</text>')
    formula = '=DATASAGE("messy_sales.csv", "What was total revenue by category?", ask_first=TRUE)'
    b.append('<defs><clipPath id="typeclip"><rect class="type" x="96" y="8" width="760" height="26"/></clipPath></defs>')
    b.append(f'<g clip-path="url(#typeclip)"><text x="98" y="26" class="mono" font-size="13.5" fill="{GREEN}">{esc(formula)}</text></g>')
    # column letters and row numbers
    gx, gy, cw, rh = 40, 41, 76, 26
    b.append(f'<rect x="1" y="{gy}" width="{W-2}" height="22" fill="{HEAD}"/>')
    for i, col in enumerate("ABCDEFGHIJKL"):
        x = gx + i * cw
        b.append(f'<line x1="{x}" y1="{gy}" x2="{x}" y2="{H-34}" stroke="{LINE}" stroke-width="0.6"/>'
                 f'<text x="{x + cw/2}" y="{gy+15}" text-anchor="middle" class="mono muted" font-size="11">{col}</text>')
    for r in range(1, 10):
        y = gy + 22 + (r - 1) * rh
        b.append(f'<line x1="1" y1="{y}" x2="{W-1}" y2="{y}" stroke="{LINE}" stroke-width="0.6"/>'
                 f'<text x="20" y="{y+17}" text-anchor="middle" class="mono muted" font-size="11">{r}</text>')
    b.append(f'<rect x="1" y="{gy+22}" width="{gx-1}" height="{H-34-gy-22}" fill="{HEAD}" opacity=".7"/>')
    # title block (left)
    b.append(f'<rect x="{gx}" y="{gy+22}" width="{cw}" height="{rh}" fill="none" stroke="{GREEN}" stroke-width="2.5"/>')
    b.append(f'<text x="{gx+18}" y="152" class="cond" font-size="72" font-weight="700" letter-spacing="-1">DataSage</text>')
    b.append(f'<text x="{gx+20}" y="188" font-size="19" font-weight="600">An agent that checks, fixes and asks</text>'
             f'<text x="{gx+20}" y="212" font-size="19" font-weight="600">before it answers.</text>')
    b.append(f'<text x="{gx+20}" y="246" class="mono muted" font-size="12.5">CSE 598 Agentic AI · Fall 2026 · Group 25</text>'
             f'<text x="{gx+20}" y="266" class="mono muted" font-size="12.5">Arizona State University</text>')
    # mini table (right)
    tx, ty, w1, w2, w3, th = 452, 86, 70, 132, 70, 27
    hdr = [("Order", w1), ("Category", w2), ("Qty", w3)]
    x = tx
    for name, w in hdr:
        b.append(f'<rect x="{x}" y="{ty}" width="{w}" height="{th}" fill="{INK}"/>'
                 f'<text x="{x+10}" y="{ty+18}" class="mono" font-size="13" fill="#fff" style="fill:#fff">{name}</text>')
        x += w
    rows = [("1001", "Electronics", "2", None), ("1002", "electronics", "5", "A"), ("1004", "Accessories", "2", None),
            ("1004", "Accessories", "2", "dup"), ("1006", "Electronics", "-1", "neg")]
    for i, (o, cat, q, kind) in enumerate(rows):
        y = ty + th * (i + 1)
        cls = {"dup": ' class="row1"', "neg": ' class="row2"'}.get(kind, "")
        b.append(f'<g{cls}>')
        b.append(f'<rect x="{tx}" y="{y}" width="{w1+w2+w3}" height="{th}" fill="#fff" stroke="{LINE}"/>')
        b.append(f'<text x="{tx+10}" y="{y+18}" class="mono" font-size="13">{o}</text>')
        if kind == "A":
            b.append(f'<rect class="fixA" x="{tx+w1}" y="{y}" width="{w2}" height="{th}" fill="{GREEN_SOFT}"/>')
            b.append(f'<text class="oldA mono" x="{tx+w1+10}" y="{y+18}" font-size="13" fill="{AMBER}">electronics</text>')
            b.append(f'<text class="newA mono" x="{tx+w1+10}" y="{y+18}" font-size="13" fill="{GREEN}">Electronics</text>')
        else:
            b.append(f'<text x="{tx+w1+10}" y="{y+18}" class="mono" font-size="13">{cat}</text>')
        if kind == "neg":
            b.append(f'<rect x="{tx+w1+w2}" y="{y}" width="{w3}" height="{th}" fill="{AMBER_SOFT}"/>')
            b.append(f'<text x="{tx+w1+w2+10}" y="{y+18}" class="mono" font-size="13" fill="{RED}">{q}</text>')
        else:
            b.append(f'<text x="{tx+w1+w2+10}" y="{y+18}" class="mono" font-size="13">{q}</text>')
        b.append('</g>')
        if kind in ("dup", "neg"):
            n = "1" if kind == "dup" else "2"
            b.append(f'<line class="strike{n}" x1="{tx+4}" y1="{y+13.5}" x2="{tx+w1+w2+w3-4}" y2="{y+13.5}" stroke="{RED}" stroke-width="1.6"/>')
            label = "duplicate · remove?" if kind == "dup" else "qty < 1 · drop row?"
            px = tx + w1 + w2 + w3 + 8
            b.append(f'<g class="ask{n}"><rect x="{px}" y="{y+2}" width="200" height="23" rx="11.5" fill="{AMBER_SOFT}" stroke="{AMBER}"/>'
                     f'<text x="{px+12}" y="{y+18}" class="mono" font-size="12" fill="{AMBER}">{esc(label)}</text>'
                     f'<rect x="{px+166}" y="{y+4.5}" width="28" height="18" rx="9" fill="{GREEN}"/>'
                     f'<text x="{px+180}" y="{y+17.5}" text-anchor="middle" font-size="12" font-weight="700" fill="#fff" style="fill:#fff">yes</text></g>')
    ay = ty + th * 6 + 24
    b.append(f'<g class="answer"><text x="{tx}" y="{ay}" class="mono" font-size="13.5" fill="{GREEN}">'
             f'&#8594; Electronics 2,245 · Accessories 830</text></g>')
    # sheet tabs
    ty2 = H - 34
    b.append(f'<rect x="1" y="{ty2}" width="{W-2}" height="33" rx="10" fill="{HEAD}"/>'
             f'<rect x="1" y="{ty2}" width="{W-2}" height="10" fill="{HEAD}"/>'
             f'<line x1="1" y1="{ty2}" x2="{W-1}" y2="{ty2}" stroke="{GRID}"/>')
    x = 50
    for i, tab in enumerate(["messy_sales.csv", "cleaned.csv", "report.md", "replay.py"]):
        w = 26 + len(tab) * 8
        active = i == 1
        b.append(f'<rect x="{x}" y="{ty2}" width="{w}" height="25" fill="{"#fff" if active else HEAD}" stroke="{GRID}"/>')
        if active:
            b.append(f'<rect x="{x}" y="{ty2+22}" width="{w}" height="3" fill="{GREEN}"/>')
        b.append(f'<text x="{x+13}" y="{ty2+17}" class="mono" font-size="12" {"" if active else "fill=\"" + MUTED + "\""}>{tab}</text>')
        x += w
    b.append(f'<text x="{W-18}" y="{ty2+17}" text-anchor="end" class="mono muted" font-size="11.5">Ready · 0 valid cells damaged</text>')
    return svg(W, H, css, "\n".join(b), "DataSage: an agent that checks, fixes and asks before it answers")


# ---------------------------------------------------------------- workflow
def workflow():
    W, H = 980, 250
    boxes = [("INPUT", "File + question", "CSV or Excel + a", "question", None),
             ("PLANNER · LLM", "Pick next step", "LLM picks a check", "or fix (tool call)", None),
             ("APPROVAL GATE", "Ask the user", "risky fixes need", "a yes", "amber"),
             ("TOOLS", "Apply + validate", "pandas runs it,", "validator checks it", None),
             ("CHECK", "Coverage check", "every needed column", "checked?", None),
             ("OUTPUT", "Answer + report", "answer + log of", "every change", "green")]
    bw, gap, x0, y0, bh = 138, 24, 16, 30, 120
    xs = [x0 + i * (bw + gap) for i in range(6)]
    step = bw + gap
    # cursor visits 0,1,2,3,4 then loops back to 1 (dashed path) and on to 5
    css = f"""
.cursor {{ animation: move 9s cubic-bezier(.6,0,.3,1) infinite; }}
@keyframes move {{
  0%, 8% {{ transform: translateX(0); }}
  14%, 22% {{ transform: translateX({step}px); }}
  28%, 36% {{ transform: translateX({2*step}px); }}
  42%, 50% {{ transform: translateX({3*step}px); }}
  56%, 64% {{ transform: translateX({4*step}px); }}
  76%, 100% {{ transform: translateX({5*step}px); }}
}}
.pulse {{ animation: pulse 9s infinite; }}
@keyframes pulse {{ 0%, 27% {{ opacity: 0; }} 30%, 36% {{ opacity: 1; }} 40%, 100% {{ opacity: 0; }} }}
.dot {{ offset-path: path('M {xs[4]+bw/2} {y0+bh} V {y0+bh+38} H {xs[1]+bw/2} V {y0+bh+4}'); offset-rotate: 0deg;
        opacity: 0; animation: dot 9s linear infinite; }}
@keyframes dot {{ 0%, 64% {{ offset-distance: 0%; opacity: 0; }} 65% {{ opacity: 1; }} 74% {{ offset-distance: 100%; opacity: 1; }} 75%, 100% {{ offset-distance: 100%; opacity: 0; }} }}
"""
    b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="#fff" stroke="{GRID}"/>']
    b.append('<defs><marker id="ah" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto">'
             f'<path d="M0,0 L9,4.5 L0,9 z" fill="{MUTED}"/></marker></defs>')
    for i, (lab, title, s1, s2, tone) in enumerate(boxes):
        x = xs[i]
        fill = {"amber": AMBER_SOFT, "green": GREEN_SOFT}.get(tone, "#fff")
        stroke = {"amber": AMBER, "green": GREEN}.get(tone, GRID)
        b.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="4" fill="{fill}" stroke="{stroke}"/>')
        b.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="24" rx="4" fill="{HEAD if not tone else fill}"/>'
                 f'<line x1="{x}" y1="{y0+24}" x2="{x+bw}" y2="{y0+24}" stroke="{stroke}" stroke-width="0.8"/>')
        b.append(f'<text x="{x+10}" y="{y0+16}" class="mono" font-size="10.5" fill="{stroke if tone else MUTED}">{esc(lab)}</text>')
        b.append(f'<text x="{x+10}" y="{y0+52}" class="cond" font-size="18" font-weight="700">{esc(title)}</text>')
        b.append(f'<text x="{x+10}" y="{y0+78}" font-size="12.5" class="muted">{esc(s1)}</text>'
                 f'<text x="{x+10}" y="{y0+95}" font-size="12.5" class="muted">{esc(s2)}</text>')
        if i < 5:
            b.append(f'<line x1="{x+bw+3}" y1="{y0+bh/2}" x2="{x+bw+gap-3}" y2="{y0+bh/2}" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#ah)"/>')
    # loop back
    lx1, lx2, ly = xs[4] + bw / 2, xs[1] + bw / 2, y0 + bh + 38
    b.append(f'<path d="M {lx1} {y0+bh+2} V {ly} H {lx2} V {y0+bh+6}" fill="none" stroke="{MUTED}" stroke-width="1.5" '
             f'stroke-dasharray="5 4" marker-end="url(#ah)"/>')
    b.append(f'<rect x="{(lx1+lx2)/2-118}" y="{ly-11}" width="236" height="22" fill="#fff"/>'
             f'<text x="{(lx1+lx2)/2}" y="{ly+4}" text-anchor="middle" class="mono muted" font-size="12">not covered &#8594; next step</text>')
    # approval pulse + moving cursor + loop dot
    b.append(f'<rect class="pulse" x="{xs[2]-5}" y="{y0-5}" width="{bw+10}" height="{bh+10}" rx="7" fill="none" stroke="{AMBER}" stroke-width="2" opacity="0"/>')
    b.append(f'<rect class="cursor" x="{xs[0]-2}" y="{y0-2}" width="{bw+4}" height="{bh+4}" rx="5" fill="none" stroke="{GREEN}" stroke-width="3"/>')
    b.append(f'<circle class="dot" r="5" fill="{GREEN}"/>')
    b.append(f'<text x="{W-16}" y="{H-14}" text-anchor="end" class="mono muted" font-size="11.5">'
             f'the loop repeats until every column the question uses has been checked</text>')
    return svg(W, H, css, "\n".join(b), "How DataSage works: input, planner, approval gate, tools and validator, coverage check, output")


# ---------------------------------------------------------------- results
def results():
    W, H = 960, 330
    rows = [("DataSage (Qwen3-30B, the default)", 95.5, "0", True),
            ("B1 · fixed cleaning script", 49.0, "0", False),
            ("B2 · single LLM call (235B)", 46.5, "119", False),
            ("B0 · stakeholder's rule-based script", 6.0, "0", False)]
    lx, bx, bw_full, y0, rh = 24, 330, 390, 96, 50
    css = """
.bar { transform-box: fill-box; transform-origin: left center; animation: grow 1.6s cubic-bezier(.2,.8,.2,1) both; }
.d1 { animation-delay: .1s; } .d2 { animation-delay: .35s; } .d3 { animation-delay: .6s; } .d4 { animation-delay: .85s; }
@keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.val { animation: fade 0.6s ease both; }
.v1 { animation-delay: 1.2s; } .v2 { animation-delay: 1.45s; } .v3 { animation-delay: 1.7s; } .v4 { animation-delay: 1.95s; }
@keyframes fade { from { opacity: 0; } to { opacity: 1; } }
"""
    b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="#fff" stroke="{GRID}"/>']
    b.append(f'<text x="{lx}" y="40" class="cond" font-size="24" font-weight="700">Right answers on 200 questions</text>')
    b.append(f'<text x="{lx}" y="64" class="muted" font-size="13.5">5 splits × (10 sales + 10 penguin tables) × 2 questions · '
             f'answer within 0.5% of the reference · same files and rules for every system</text>')
    b.append(f'<text x="{bx+bw_full+24}" y="{y0-10}" class="mono muted" font-size="11.5">right answers</text>'
             f'<text x="{W-24}" y="{y0-10}" text-anchor="end" class="mono muted" font-size="11.5">damaged cells</text>')
    for i, (name, v, dmg, hero) in enumerate(rows):
        y = y0 + i * rh
        if hero:
            b.append(f'<rect x="12" y="{y-4}" width="{W-24}" height="{rh-4}" rx="4" fill="{GREEN_SOFT}"/>')
        b.append(f'<text x="{lx}" y="{y+25}" font-size="14.5" font-weight="{700 if hero else 500}">{esc(name)}</text>')
        b.append(f'<rect x="{bx}" y="{y+8}" width="{bw_full}" height="24" rx="4" fill="{HEAD}"/>')
        b.append(f'<rect class="bar d{i+1}" x="{bx}" y="{y+8}" width="{bw_full*v/100:.1f}" height="24" rx="4" '
                 f'fill="{GREEN if hero else GRAY_BAR}"/>')
        b.append(f'<text class="val v{i+1} mono" x="{bx+bw_full+24}" y="{y+26}" font-size="17" font-weight="700" '
                 f'fill="{GREEN if hero else INK}">{v:.1f}%</text>')
        b.append(f'<text class="val v{i+1} mono" x="{W-24}" y="{y+26}" text-anchor="end" font-size="17" font-weight="700" '
                 f'fill="{RED if dmg != "0" else INK}">{dmg}</text>')
    b.append(f'<text x="{lx}" y="{H-20}" class="mono muted" font-size="11.5">DataSage 95% range 92.0 to 98.5 · '
             f'4 runs 94.0 to 96.0 · hard split (343 to 1,935 rows): 100% after the grouping fix</text>')
    return svg(W, H, css, "\n".join(b), "Right answers on 200 questions: DataSage 95.5%, B1 49.0%, B2 46.5%, B0 6.0%")


if __name__ == "__main__":
    for name, fn in (("banner", banner), ("workflow", workflow), ("results", results)):
        (HERE / f"{name}.svg").write_text(fn())
        print("wrote", name + ".svg")
