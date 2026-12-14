"""Grow a sunflower garden from the data in profile-3d-contrib/profile-green.svg."""
import math, random, re
import xml.etree.ElementTree as ET

SRC = "profile-3d-contrib/profile-green.svg"
OUT = "assets/sunflower-garden.svg"
NS = "{http://www.w3.org/2000/svg}"

# (petal, petal shade, centre)
COLORS = [("#ffd23f", "#f4a300", "#6b3a12"), ("#ff8c2b", "#e2600c", "#5a2708"),
          ("#ff5d73", "#d93654", "#4a1420"), ("#ff7ac8", "#d94a9e", "#51183c"),
          ("#b98cff", "#8c5be0", "#35185c"), ("#fff1a8", "#ffd23f", "#7a4a14")]


def read_levels():
    """One level (0-4) per day, oldest first."""
    levels = []
    for g in ET.parse(SRC).iter(NS + "g"):
        for rect in g.findall(NS + "rect"):
            m = re.fullmatch(r"cont-top-(\d)", rect.get("class", ""))
            if m:
                levels.append(int(m.group(1)))
                break
    if not levels:
        raise SystemExit("no contribution cells found in " + SRC)
    return levels


def petals(r, n, color, turn=0):
    return "".join(
        f'<ellipse cy="{-r * .62:.1f}" rx="{r * .24:.1f}" ry="{r * .5:.1f}" fill="{color}" '
        f'transform="rotate({i * 360 / n + turn:.0f})"/>' for i in range(n))


def plant(level, x, y, rnd, delay):
    if level == 0:
        return (f'<path d="M{x-4:.1f} {y}q1-4 2-5q0 3 2 5q1-5 3-7q0 4 1 7" '
                f'fill="#4f9e4a" opacity=".75"/>')
    height = [0, 14, 22, 30, 40][level] + rnd.uniform(-2, 2)
    stem = (f'<path d="M0 0q{rnd.uniform(-3, 3):.1f} {-height/2:.1f} 0 {-height:.1f}" '
            f'stroke="#2f7d32" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
    leaf = (f'<ellipse cx="-3.5" cy="{-height*.4:.1f}" rx="4" ry="1.8" fill="#6cc04a" transform="rotate(25 -3.5 {-height*.4:.1f})"/>'
            f'<ellipse cx="3.5" cy="{-height*.55:.1f}" rx="4" ry="1.8" fill="#57ad3f" transform="rotate(-25 3.5 {-height*.55:.1f})"/>')
    petal, shade, centre = rnd.choice(COLORS)
    if level == 1:  # bud
        head = (f'<ellipse rx="4" ry="5.5" fill="{petal}"/>'
                f'<path d="M-4.5 0q4.5 9 9 0q-4.5 3-9 0" fill="#3f9142"/>')
    else:
        r = [0, 0, 10, 13, 16][level]
        head = (petals(r, 12, shade, 15) + petals(r * .86, 12, petal) +
                f'<circle r="{r*.4:.1f}" fill="{centre}"/>'
                f'<circle r="{r*.2:.1f}" fill="#2b1708" opacity=".55"/>')
    return (f'<g transform="translate({x:.1f} {y:.1f})"><g class="grow" style="animation-delay:{delay:.2f}s">'
            f'<g class="sway" style="animation-delay:-{rnd.uniform(0, 4):.2f}s">{stem}{leaf}'
            f'<g transform="translate(0 {-height:.1f})">{head}</g></g></g></g>')


def main():
    levels = read_levels()
    weeks = math.ceil(len(levels) / 7)
    step_x, step_y = 21, 34
    width, height = 60 + weeks * step_x + 20, 450
    rnd = random.Random(10)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Sunflower garden grown from my GitHub contributions">',
           '<style>.grow{animation:grow 1s cubic-bezier(.3,1.5,.5,1) both}.sway{animation:sway 4s ease-in-out infinite}'
           '@keyframes grow{from{transform:scale(0)}to{transform:scale(1)}}'
           '@keyframes sway{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}'
           '.fly{animation:fly 7s ease-in-out infinite alternate}@keyframes fly{to{transform:translate(70px,18px)}}'
           '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>',
           '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fd3ff"/><stop offset="1" stop-color="#fff3d6"/></linearGradient>'
           '<linearGradient id="soil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a8dc6a"/><stop offset="1" stop-color="#2f7a38"/></linearGradient></defs>',
           f'<clipPath id="c"><rect width="{width}" height="{height}" rx="16"/></clipPath><g clip-path="url(#c)">',
           f'<rect width="{width}" height="{height}" fill="url(#sky)"/>',
           f'<circle cx="{width-80}" cy="52" r="27" fill="#ffe066"/><circle cx="{width-80}" cy="52" r="38" fill="#ffe066" opacity=".3"/>']
    for cx, cy in ((170, 50), (520, 36), (820, 62)):
        out.append(f'<g fill="#fff" opacity=".85"><ellipse cx="{cx}" cy="{cy}" rx="38" ry="13"/><ellipse cx="{cx+8}" cy="{cy-9}" rx="22" ry="13"/></g>')
    out.append(f'<path d="M0 108Q{width*.25} 72 {width*.5} 102T{width} 92V{height}H0Z" fill="#c3e88d"/>')
    out.append(f'<path d="M0 116Q{width*.3} 100 {width*.6} 114T{width} 108V{height}H0Z" fill="url(#soil)"/>')
    for day in range(7):  # back row first so front flowers overlap it
        for week in range(weeks):
            i = week * 7 + day
            if i >= len(levels):
                continue
            x = 40 + week * step_x + (day % 2) * 8 + rnd.uniform(-2, 2)
            y = 144 + day * step_y + rnd.uniform(-3, 3)
            out.append(plant(levels[i], x, y, rnd, week * .04 + day * .05))
    # decorative front border: big sunflowers, not contribution data
    for n, x in enumerate(range(14, width, 34)):
        h, r = rnd.uniform(34, 56), rnd.uniform(14, 19)
        out.append(f'<g transform="translate({x} {height+4})"><g class="grow" style="animation-delay:{n*.03:.2f}s"><g class="sway" style="animation-delay:-{rnd.uniform(0, 4):.2f}s">'
                   f'<path d="M0 0V{-h:.0f}" stroke="#1f6b2a" stroke-width="3.5"/>'
                   f'<ellipse cx="-9" cy="{-h*.3:.0f}" rx="11" ry="5" fill="#4ea83a" transform="rotate(28 -9 {-h*.3:.0f})"/>'
                   f'<ellipse cx="9" cy="{-h*.45:.0f}" rx="11" ry="5" fill="#3c9234" transform="rotate(-28 9 {-h*.45:.0f})"/>'
                   f'<g transform="translate(0 {-h:.0f})">{petals(r, 14, "#f4a300", 13)}{petals(r*.88, 14, "#ffd93b")}'
                   f'<circle r="{r*.42:.1f}" fill="#6b3a12"/><circle r="{r*.24:.1f}" fill="#3d1f08"/></g></g></g></g>')
    for bx, by, col, d in ((230, 95, "#ff6fb5", 0), (640, 80, "#7c5cff", 2), (930, 110, "#ff8c2b", 4)):
        out.append(f'<g transform="translate({bx} {by})"><g class="fly" style="animation-delay:-{d}s" fill="{col}">'
                   '<ellipse cx="-4" cy="-2" rx="4.5" ry="5.5"/><ellipse cx="4" cy="-2" rx="4.5" ry="5.5"/><rect x="-1" y="-6" width="2" height="11" rx="1" fill="#333"/></g></g>')
    out.append("</g></svg>")
    open(OUT, "w").write("".join(out))
    print(f"{len(levels)} days, {sum(l > 0 for l in levels)} active -> {OUT}")


if __name__ == "__main__":
    main()