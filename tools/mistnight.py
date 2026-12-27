"""Generate the site background: a misty spired city with a lone cloaked figure on a
rooftop, faint blue threads to nearby spire tips, lit windows and drifting embers.
Writes two versions of the same scene: night (dark mode) and dawn (light mode).

Output is deterministic (fixed seeds), so re-running reproduces the committed images.

Usage (needs librsvg's `rsvg-convert`; `sips` is macOS-only, any JPEG converter works):
    python3 tools/mistnight.py /tmp/bg                    # writes mistnight.svg and mistdawn.svg
    for n in mistnight mistdawn; do
        rsvg-convert -w 2560 /tmp/bg/$n.svg -o /tmp/bg/$n.png
        sips -s format jpeg -s formatOptions 88 /tmp/bg/$n.png --out assets/img/backgrounds/$n.jpg
    done
"""
import math
import pathlib
import random
import sys

# Same scene, two palettes. "disc" is the moon at night and the sun at dawn.
PALETTES = {
    "mistnight": dict(
        sky=("#0b1120", "#1e293b", "#334155"), disc=("#e2e8f0", "#cbd5e1", "#94a3b8"),
        disc_opacity=(".72", ".58", ".3"), halo=("#cbd5e1", "#94a3b8"), bank="#334155",
        far="#1e293b", near="#0b1120", figure="#05080f", mist=("#cbd5e1", "#e2e8f0"),
        ash="#e2e8f0", thread=("#bfdbfe", "#60a5fa"), glow="#93c5fd",
    ),
    "mistdawn": dict(
        sky=("#a5c8ec", "#d3e3f3", "#fbe3c6"), disc=("#fffbeb", "#fef3c7", "#fde68a"),
        disc_opacity=("1", ".95", ".7"), halo=("#fef3c7", "#fde68a"), bank="#e6eef7",
        far="#a3bad4", near="#6f8bab", figure="#1e293b", mist=("#ffffff", "#f8fafc"),
        ash="#64748b", thread=("#1d4ed8", "#2563eb"), glow="#3b82f6",
    ),
}

W, H = 1600, 900  # SVG coordinate space; render larger with `rsvg-convert -w`

# Blur filters use user-space regions so thin/flat shapes aren't clipped at their bounding box.
FILTER_REGION = 'filterUnits="userSpaceOnUse" x="-400" y="-400" width="2400" height="1700"'


def defs(c):
    """Shared filters and gradients for palette `c`."""
    sky, disc, op, halo = c["sky"], c["disc"], c["disc_opacity"], c["halo"]
    return (
        f'<filter id="bm" {FILTER_REGION}><feGaussianBlur stdDeviation="22"/></filter>'
        f'<filter id="bl" {FILTER_REGION}><feGaussianBlur stdDeviation="45"/></filter>'
        '<filter id="bs"><feGaussianBlur stdDeviation="1.2"/></filter>'
        f'<filter id="soft" {FILTER_REGION}><feGaussianBlur stdDeviation=".8"/></filter>'
        f'<filter id="glow" {FILTER_REGION}><feGaussianBlur stdDeviation="3"/></filter>'
        f'<filter id="moonblur" {FILTER_REGION}><feGaussianBlur stdDeviation="5"/></filter>'
        # Moon or sun: uneven disc that fades toward its rim, plus a wide halo with no visible edge.
        f'<radialGradient id="moon" cx=".45" cy=".42" r=".6">'
        f'<stop offset="0" stop-color="{disc[0]}" stop-opacity="{op[0]}"/>'
        f'<stop offset=".6" stop-color="{disc[1]}" stop-opacity="{op[1]}"/>'
        f'<stop offset="1" stop-color="{disc[2]}" stop-opacity="{op[2]}"/></radialGradient>'
        f'<radialGradient id="halo">'
        f'<stop offset="0" stop-color="{halo[0]}" stop-opacity=".42"/>'
        f'<stop offset=".25" stop-color="{halo[0]}" stop-opacity=".24"/>'
        f'<stop offset=".55" stop-color="{halo[1]}" stop-opacity=".09"/>'
        f'<stop offset="1" stop-color="{halo[1]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{sky[0]}"/><stop offset=".6" stop-color="{sky[1]}"/>'
        f'<stop offset="1" stop-color="{sky[2]}"/></linearGradient>'
    )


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


def windows(seed, roofs, skip_x):
    """Warm lit windows on the flat-roofed towers, leaving the tower at skip_x dark."""
    r = random.Random(seed)
    s = ""
    for x0, x1, top in roofs:
        if x0 <= skip_x <= x1:
            continue
        cols = int((x1 - x0 - 8) // 12)
        pad = (x1 - x0 - (cols * 12 - 7)) / 2  # centre the window grid
        for row in range(4):
            for col in range(cols):
                if r.random() > .3:
                    continue
                x, y = x0 + pad + col * 12, top + 14 + row * 17
                color = r.choice(("#fbbf24", "#fcd34d", "#f59e0b"))
                s += (f'<rect x="{x - 3:.1f}" y="{y - 3:.1f}" width="11" height="14" fill="#f59e0b" '
                      f'opacity=".45" filter="url(#glow)"/>'
                      f'<rect x="{x:.1f}" y="{y:.1f}" width="5" height="8" fill="{color}" '
                      f'opacity="{r.uniform(.75, 1):.2f}"/>')
    return s


def embers(seed, n):
    """Glowing flakes among the ash: tilted soft-edged ovals, mostly faint with a few bright ones."""
    r = random.Random(seed)
    s = ""
    for _ in range(n):
        x, y = r.uniform(0, W), H * r.uniform(.05, 1) ** .7  # denser towards the rooftops
        heat = r.random() ** 2.2  # skewed low, so bright flakes are rare
        rx = 1.6 + 2.6 * heat + r.uniform(0, .8)
        ry = rx * r.uniform(.4, .65)
        o = .4 + .5 * heat
        turn = f'transform="rotate({r.uniform(0, 180):.0f} {x:.0f} {y:.0f})"'
        s += (f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx * 3.2:.1f}" ry="{ry * 2.2:.1f}" {turn} '
              f'fill="#f97316" opacity="{o * .45:.2f}" filter="url(#glow)"/>'
              f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.1f}" ry="{ry:.1f}" {turn} '
              f'fill="#fb923c" opacity="{o:.2f}" filter="url(#soft)"/>')
    return s


def figure(fx, fy, color):
    """Cloaked figure standing at (fx, fy), cloak streaming right in tattered strips."""
    return (
        f'<path d="M{fx - 4:.0f},{fy:.0f} L{fx - 6:.0f},{fy - 22:.0f} Q{fx:.0f},{fy - 30:.0f} '
        f'{fx + 6:.0f},{fy - 22:.0f} L{fx + 4:.0f},{fy:.0f} Z" fill="{color}"/>'
        f'<circle cx="{fx:.0f}" cy="{fy - 31:.0f}" r="4.2" fill="{color}"/>'
        f'<path d="M{fx - 4:.0f},{fy - 27:.0f} C{fx + 14:.0f},{fy - 30:.0f} {fx + 30:.0f},{fy - 18:.0f} {fx + 44:.0f},{fy - 8:.0f} '
        f'L{fx + 36:.0f},{fy - 6:.0f} L{fx + 38:.0f},{fy - 1:.0f} L{fx + 28:.0f},{fy - 3:.0f} L{fx + 27:.0f},{fy + 2:.0f} L{fx + 16:.0f},{fy - 2:.0f} '
        f'C{fx + 8:.0f},{fy - 8:.0f} {fx + 2:.0f},{fy - 16:.0f} {fx - 4:.0f},{fy - 27:.0f} Z" fill="{color}"/>'
    )


def threads(cx, cy, targets, bright, deep):
    """Glowing lines from the figure's chest (cx, cy) to each target; returns (gradient defs, shapes)."""
    grads, lines = "", ""
    for i, (tx, ty) in enumerate(targets):
        grads += (f'<linearGradient id="t{i}" gradientUnits="userSpaceOnUse" x1="{cx:.0f}" y1="{cy:.0f}" x2="{tx:.0f}" y2="{ty:.0f}">'
                  f'<stop offset="0" stop-color="{bright}" stop-opacity=".95"/>'
                  f'<stop offset="1" stop-color="{deep}" stop-opacity=".35"/></linearGradient>')
        seg = f'x1="{cx:.0f}" y1="{cy:.0f}" x2="{tx:.0f}" y2="{ty:.0f}"'
        lines += (f'<line {seg} stroke="{deep}" stroke-width="5" opacity=".25" filter="url(#bs)"/>'
                  f'<line {seg} stroke="url(#t{i})" stroke-width="1.3"/>'
                  f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="2.2" fill="{bright}" opacity=".8"/>')
    return grads, lines


def build(c):
    """Draw the scene with palette `c`; shapes are identical across palettes."""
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
    grads, lines = threads(cx, cy, targets, *c["thread"])
    glow = f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="10" fill="{c["glow"]}" opacity=".55" filter="url(#bs)"/>'

    body = (
        '<rect width="100%" height="100%" fill="url(#sky)"/>'
        '<circle cx="380" cy="230" r="340" fill="url(#halo)"/>'
        '<circle cx="380" cy="230" r="66" fill="url(#moon)" filter="url(#moonblur)"/>'
        # Mist banks drifting across the moon.
        f'<ellipse cx="330" cy="268" rx="190" ry="15" fill="{c["bank"]}" opacity=".6" filter="url(#bm)"/>'
        f'<ellipse cx="450" cy="222" rx="130" ry="9" fill="{c["bank"]}" opacity=".45" filter="url(#bm)"/>'
        f'<polygon points="{far}" fill="{c["far"]}"/>'
        + wisps(4, 9, c["mist"][0], .22) + mist(6, 640, 12, c["mist"][1], .2)
        + f'<polygon points="{near}" fill="{c["near"]}"/>'
        + windows(10, near_roofs, fx)
        + lines + glow + figure(fx, fy, c["figure"])
        + wisps(7, 10, c["mist"][1], .2) + mist(8, 840, 16, c["mist"][0], .3)
        + ash(9, 220, c["ash"], (.15, .45))
        + embers(11, 40)
    )
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<defs>{defs(c)}{grads}</defs>{body}</svg>')
    return svg, (fx, fy), len(targets)


def main():
    if len(sys.argv) != 2:
        sys.exit(f"usage: python3 {sys.argv[0]} <output-dir>")
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, palette in PALETTES.items():
        svg, (fx, fy), n = build(palette)
        (out / f"{name}.svg").write_text(svg)
        print(f"wrote {out / name}.svg: figure at ({fx:.0f},{fy:.0f}), threads to {n} spires")


if __name__ == "__main__":
    main()
