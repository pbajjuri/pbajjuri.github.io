"""Draw the RSA loop diagram: powers of 13 on Bob's clock of size 22, starting at the message
itself, with a lap of 10 steps and the lock (power 3) and unlock (power 21) marked.

Colours come from the .diagram rules in assets/css/custom.css, so the inlined SVG follows light/dark mode.
Usage: python3 tools/rsaloop.py assets/img/rsa-loop.svg
"""
import math
import pathlib
import sys

N, MSG, LAP, PUBLIC, PRIVATE = 22, 13, 10, 3, 7
W, H, CX, CY, R, NODE = 480, 620, 240, 226, 138, 24
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def text(x, y, s, size, cls, anchor="middle", weight=400):
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{s}</text>'


def build():
    stops = [pow(MSG, i + 1, N) for i in range(LAP)]  # starts at the message, power 1
    locked = pow(MSG, PUBLIC, N)
    assert pow(MSG, LAP + 1, N) == MSG and len(set(stops)) == LAP
    assert pow(locked, PRIVATE, N) == MSG and PUBLIC * PRIVATE == 2 * LAP + 1

    angle = lambda i: 2 * math.pi * i / LAP
    at = lambda i, r: (CX + r * math.sin(angle(i)), CY - r * math.cos(angle(i)))
    gap = (NODE + 5) / R
    s = ""
    for i in range(LAP):  # arc from stop i to i+1; the first ones, up to the public power, are the "lock"
        a, b = angle(i) + gap, angle(i + 1) - gap - .05
        x1, y1, x2, y2 = CX + R * math.sin(a), CY - R * math.cos(a), CX + R * math.sin(b), CY - R * math.cos(b)
        cls = "d-warm" if i < PUBLIC - 1 else "d-cool"
        s += f'<path class="{cls}-line" d="M{x1:.1f} {y1:.1f} A{R} {R} 0 0 1 {x2:.1f} {y2:.1f}" fill="none" stroke-width="3" marker-end="url(#{cls}-head)"/>'
    for i, v in enumerate(stops):
        x, y = at(i, R)
        hot = v in (MSG, locked)
        s += f'<circle class="{"d-warm" if hot else "d-cool"}-fill" cx="{x:.1f}" cy="{y:.1f}" r="{NODE}"/>' + text(x, y + 7, v, 20, "d-on", weight=700)
        power = f"{MSG}{str(i + 1).translate(SUP)}"
        if i % (LAP // 2) == 0:  # top and bottom stops: one line above or below
            s += text(x, y - NODE - 12 if i == 0 else y + NODE + 22, ("start: " if i == 0 else "") + f"{power} mod {N}", 15, "d-muted")
        else:  # side stops: two short lines beside the circle, so the text stays readable on phones
            right = i < LAP / 2
            lx, anchor = (x + NODE + 8, "start") if right else (x - NODE - 8, "end")
            s += text(lx, y - 1, power, 15, "d-muted", anchor) + text(lx, y + 15, f"mod {N}", 13, "d-muted", anchor)
    s += text(CX, CY - 22, f"× {MSG} each step", 17, "d-muted")
    s += text(CX, CY + 8, f"1 lap = {LAP} steps", 21, "d-text", weight=700)
    s += text(CX, CY + 34, f"on a clock of size {N}", 15, "d-muted")

    y = 458
    for label, sum_, note, result in (
        ("Lock", f"{MSG}{str(PUBLIC).translate(SUP)}", f"public power, e = {PUBLIC}", locked),
        ("Unlock", f"{locked}{str(PRIVATE).translate(SUP)}", f"private power, d = {PRIVATE}", MSG),
    ):
        s += text(84, y, label, 19, "d-warm-text", "start", 700) + text(166, y, f"{sum_} mod {N}", 19, "d-text", "start", 700)
        s += text(290, y, "=", 19, "d-muted") + text(166, y + 24, note, 15, "d-muted", "start")
        s += f'<circle class="d-warm-fill" cx="326" cy="{y - 6}" r="18"/>' + text(326, y + 1, result, 18, "d-on", weight=700)
        y += 62
    total = PUBLIC * PRIVATE
    s += text(CX, y + 4, f'Together: {MSG}<tspan dy="-6" font-size="11">{PUBLIC}×{PRIVATE}</tspan><tspan dy="6"> mod {N} = {MSG}{str(total).translate(SUP)} mod {N} = {pow(MSG, total, N)} '
              f'(2 laps + 1)</tspan>', 15, "d-text")
    heads = "".join(
        f'<marker id="{c}-head" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
        f'<path class="{c}-fill" d="M0 0 L10 5 L0 10 z"/></marker>' for c in ("d-warm", "d-cool"))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H - 16}" aria-hidden="true"><defs>{heads}</defs>{s}</svg>\n'


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(f"usage: python3 {sys.argv[0]} <output.svg>")
    pathlib.Path(sys.argv[1]).write_text(build())
