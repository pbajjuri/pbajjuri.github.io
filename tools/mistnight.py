"""Generate the homepage background: a misty spired city at night, with a lone
cloaked figure on a rooftop and faint blue threads to nearby spire tips.

Output is deterministic (fixed seeds), so re-running reproduces the committed image.

Usage (needs librsvg's `rsvg-convert`; `sips` is macOS-only, any JPEG converter works):
    python3 tools/mistnight.py /tmp/bg                    # writes /tmp/bg/mistnight.svg
    rsvg-convert -w 2560 /tmp/bg/mistnight.svg -o /tmp/bg/mistnight.png
    sips -s format jpeg -s formatOptions 88 /tmp/bg/mistnight.png \
        --out assets/img/backgrounds/mistnight.jpg
"""
import math
import pathlib
import random
import sys

W, H = 1600, 900  # SVG coordinate space; render larger with `rsvg-convert -w`

# Blur filters use user-space regions so thin/flat shapes aren't clipped at their bounding box.
FILTER_REGION = 'filterUnits="userSpaceOnUse" x="-400" y="-400" width="2400" height="1700"'
DEFS = (
    f'<filter id="bm" {FILTER_REGION}><feGaussianBlur stdDeviation="22"/></filter>'
    f'<filter id="bl" {FILTER_REGION}><feGaussianBlur stdDeviation="45"/></filter>'
    '<filter id="bs"><feGaussianBlur stdDeviation="1.2"/></filter>'
    f'<filter id="moonblur" {FILTER_REGION}><feGaussianBlur stdDeviation="5"/></filter>'
    # Moon: dim, uneven disc that fades toward its rim, plus a wide halo with no visible edge.
    '<radialGradient id="moon" cx=".45" cy=".42" r=".6">'
    '<stop offset="0" stop-color="#e2e8f0" stop-opacity=".72"/>'
    '<stop offset=".6" stop-color="#cbd5e1" stop-opacity=".58"/>'
    '<stop offset="1" stop-color="#94a3b8" stop-opacity=".3"/></radialGradient>'
    '<radialGradient id="halo">'
    '<stop offset="0" stop-color="#cbd5e1" stop-opacity=".42"/>'
    '<stop offset=".25" stop-color="#cbd5e1" stop-opacity=".24"/>'
    '<stop offset=".55" stop-color="#94a3b8" stop-opacity=".09"/>'
    '<stop offset="1" stop-color="#94a3b8" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#0b1120"/><stop offset=".6" stop-color="#1e293b"/>'
    '<stop offset="1" stop-color="#334155"/></linearGradient>'
)
SILHOUETTE = "#05080f"


def skyline(seed, base, hmin, hmax, step=(18, 60), spire_p=0.25, tips=None, roofs=None):
    """Procedural city of towers and needle spires -> SVG polygon points.

    Appends spire tips (x, y) to `tips` and wide flat roofs (x0, x1, y) to `roofs` if given.
    """
    r = random.Random(seed)
    x = -20
    pts = [(-20, H)]
    while x < W + 40:
        w = r.uniform(*step)
        top = base - r.uniform(hmin, hmax)
        if r.random() < spire_p:  # tall needle spire
            spire = r.uniform(60, 220)
            pts += [(x, top), (x + w * 0.35, top), (x + w * 0.5, top - spire), (x + w * 0.65, top), (x + w, top)]
            if tips is not None:
                tips.append((x + w * 0.5, top - spire))
        elif r.random() < 0.35:  # peaked roof
            pts += [(x, top), (x + w / 2, top - r.uniform(15, 45)), (x + w, top)]
        else:  # flat roof
            pts += [(x, top), (x + w, top)]
            if roofs is not None and w > 30:
                roofs.append((x, x + w, top))
        x += w
        pts.append((x, base - r.uniform(0, hmin * 0.6)))
    pts.append((W + 40, H))
    return " ".join(f"{a:.0f},{b:.0f}" for a, b in pts)


def mist(seed, y, n, color, op):
    """Soft horizontal mist banks around height y."""
    r = random.Random(seed)
    return "".join(
        f'<ellipse cx="{r.uniform(-100, W + 100):.0f}" cy="{y + r.uniform(-40, 40):.0f}" '
        f'rx="{r.uniform(250, 600):.0f}" ry="{r.uniform(30, 80):.0f}" fill="{color}" '
        f'opacity="{op * r.uniform(.5, 1):.2f}" filter="url(#bl)"/>'
        for _ in range(n)
    )


def wisps(seed, n, color, op):
    """Swirling mist ribbons."""
    r = random.Random(seed)
    s = ""
    for _ in range(n):
        y = r.uniform(200, 800)
        x0 = r.uniform(-300, W)
        d = f"M{x0:.0f},{y:.0f} " + " ".join(
            f"C{x0 + i * 260 + 80:.0f},{y - r.uniform(40, 120):.0f} "
            f"{x0 + i * 260 + 180:.0f},{y + r.uniform(40, 120):.0f} "
            f"{x0 + (i + 1) * 260:.0f},{y + r.uniform(-30, 30):.0f}"
            for i in range(4)
        )
        s += (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{r.uniform(18, 50):.0f}" '
              f'stroke-linecap="round" opacity="{op * r.uniform(.4, 1):.2f}" filter="url(#bm)"/>')
    return s


def ash(seed, n, color, op_range):
    """Falling ash flakes; the largest get a slight blur."""
    r = random.Random(seed)
    s = ""
    for _ in range(n):
        x, y, sz = r.uniform(0, W), r.uniform(0, H), r.uniform(1.2, 4.5)
        rot = r.uniform(0, 180)
        o = r.uniform(*op_range)
        blur = ' filter="url(#bs)"' if sz > 3.5 else ""
        s += (f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{sz:.1f}" ry="{sz * 0.55:.1f}" '
              f'transform="rotate({rot:.0f} {x:.0f} {y:.0f})" fill="{color}" opacity="{o:.2f}"{blur}/>')
    return s


def figure(fx, fy):
    """Cloaked figure standing at (fx, fy), cloak streaming right in tattered strips."""
    return (
        f'<path d="M{fx - 4:.0f},{fy:.0f} L{fx - 6:.0f},{fy - 22:.0f} Q{fx:.0f},{fy - 30:.0f} '
        f'{fx + 6:.0f},{fy - 22:.0f} L{fx + 4:.0f},{fy:.0f} Z" fill="{SILHOUETTE}"/>'
        f'<circle cx="{fx:.0f}" cy="{fy - 31:.0f}" r="4.2" fill="{SILHOUETTE}"/>'
        f'<path d="M{fx - 4:.0f},{fy - 27:.0f} C{fx + 14:.0f},{fy - 30:.0f} {fx + 30:.0f},{fy - 18:.0f} {fx + 44:.0f},{fy - 8:.0f} '
        f'L{fx + 36:.0f},{fy - 6:.0f} L{fx + 38:.0f},{fy - 1:.0f} L{fx + 28:.0f},{fy - 3:.0f} L{fx + 27:.0f},{fy + 2:.0f} L{fx + 16:.0f},{fy - 2:.0f} '
        f'C{fx + 8:.0f},{fy - 8:.0f} {fx + 2:.0f},{fy - 16:.0f} {fx - 4:.0f},{fy - 27:.0f} Z" fill="{SILHOUETTE}"/>'
    )


def threads(cx, cy, targets):
    """Glowing lines from the figure's chest (cx, cy) to each target; returns (gradient defs, shapes)."""
    grads, lines = "", ""
    for i, (tx, ty) in enumerate(targets):
        grads += (f'<linearGradient id="t{i}" gradientUnits="userSpaceOnUse" x1="{cx:.0f}" y1="{cy:.0f}" x2="{tx:.0f}" y2="{ty:.0f}">'
                  '<stop offset="0" stop-color="#bfdbfe" stop-opacity=".95"/>'
                  '<stop offset="1" stop-color="#60a5fa" stop-opacity=".35"/></linearGradient>')
        seg = f'x1="{cx:.0f}" y1="{cy:.0f}" x2="{tx:.0f}" y2="{ty:.0f}"'
        lines += (f'<line {seg} stroke="#60a5fa" stroke-width="5" opacity=".25" filter="url(#bs)"/>'
                  f'<line {seg} stroke="url(#t{i})" stroke-width="1.3"/>'
                  f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="2.2" fill="#bfdbfe" opacity=".8"/>')
    return grads, lines


def build():
    near_tips, near_roofs = [], []
    far = skyline(21, 640, 90, 230, spire_p=.35)
    near = skyline(22, 790, 60, 180, step=(25, 75), spire_p=.25, tips=near_tips, roofs=near_roofs)

    # Figure stands on the flat near-layer roof closest to x=720.
    x0, x1, fy = min(near_roofs, key=lambda roof: abs((roof[0] + roof[1]) / 2 - 720))
    fx = (x0 + x1) / 2
    cx, cy = fx, fy - 20  # chest: thread origin

    # Threads go to the 6 closest visible (near-layer) spire tips above the figure.
    dist = lambda t: math.hypot(t[0] - cx, t[1] - cy)
    targets = sorted((t for t in near_tips if t[1] < cy - 15 and dist(t) > 80), key=dist)[:6]
    grads, lines = threads(cx, cy, targets)
    glow = f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="10" fill="#93c5fd" opacity=".55" filter="url(#bs)"/>'

    body = (
        '<rect width="100%" height="100%" fill="url(#sky)"/>'
        '<circle cx="380" cy="230" r="340" fill="url(#halo)"/>'
        '<circle cx="380" cy="230" r="66" fill="url(#moon)" filter="url(#moonblur)"/>'
        # Mist banks drifting across the moon.
        '<ellipse cx="330" cy="268" rx="190" ry="15" fill="#334155" opacity=".6" filter="url(#bm)"/>'
        '<ellipse cx="450" cy="222" rx="130" ry="9" fill="#334155" opacity=".45" filter="url(#bm)"/>'
        f'<polygon points="{far}" fill="#1e293b"/>'
        + wisps(4, 9, "#cbd5e1", .22) + mist(6, 640, 12, "#e2e8f0", .2)
        + f'<polygon points="{near}" fill="#0b1120"/>'
        + lines + glow + figure(fx, fy)
        + wisps(7, 10, "#e2e8f0", .2) + mist(8, 840, 16, "#cbd5e1", .3)
        + ash(9, 220, "#e2e8f0", (.15, .45))
    )
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<defs>{DEFS}{grads}</defs>{body}</svg>')
    return svg, (fx, fy), len(targets)


def main():
    if len(sys.argv) != 2:
        sys.exit(f"usage: python3 {sys.argv[0]} <output-dir>")
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    svg, (fx, fy), n = build()
    (out / "mistnight.svg").write_text(svg)
    print(f"wrote {out / 'mistnight.svg'}: figure at ({fx:.0f},{fy:.0f}), threads to {n} spires")


if __name__ == "__main__":
    main()
