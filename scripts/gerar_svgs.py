"""Gera os SVGs animados do perfil. Uso: python scripts/gerar_svgs.py"""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
W, H, GROUND = 1000, 380, 330

FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01111 10000 10000 10011 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "J": "00111 00001 00001 00001 10001 10001 01110",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "!": "00100 00100 00100 00100 00100 00000 00100", " ": "00000 " * 7,
}
# Acentos: (letra base, pixels extras fora da caixa 5x7)
ACCENT = {"Ã": ("A", [(1, -3), (3, -3), (2, -2), (4, -3)]), "Ç": ("C", [(2, 7), (2, 8)])}


def path(pixels, s=1, ox=0, oy=0):
    """Une pixels vizinhos na horizontal para manter o arquivo pequeno."""
    d, todo = "", sorted(set(pixels), key=lambda p: (p[1], p[0]))
    i = 0
    while i < len(todo):
        x, y = todo[i]
        n = 1
        while i + n < len(todo) and todo[i + n] == (x + n, y):
            n += 1
        d += f"M{ox + x * s} {oy + y * s}h{n * s}v{s}h-{n * s}z"
        i += n
    return d


def text(t, s, ox=0, oy=0):
    px = []
    for i, ch in enumerate(t):
        base, extra = ACCENT.get(ch, (ch, []))
        rows = FONT[base].split()
        px += [(i * 6 + x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "1"]
        px += [(i * 6 + x, y) for x, y in extra]
    return path(px, s, ox, oy)


def sprite(rows, pal, s, ox=0, oy=0):
    out = ""
    for key, color in pal.items():
        px = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == key]
        if px:
            out += f'<path fill="{color}" d="{path(px, s, ox, oy)}"/>'
    return out


HERO_TOP = """
.......hhhh...s.
......hhhhhh..s.
......hhffff..s.
......hhfefe..s.
......hhffff..s.
....cchhhff...s.
...cccaaaaaa.ggg
..ccccaaaaaaaag.
.cccccaaaaaa..g.
cccccc.bbbb.....
cccc..aaaaa.....""".split()
HERO_A = HERO_TOP + "ccc..aa..aa..... .c...aa...aa.... ....kk.....kk...".split()
HERO_B = HERO_TOP[:-2] + ".ccccc.bbbb..... .cccc.aaaaa..... ..cc..aaaa...... ...c...aaa...... .......kkk......".split()
HERO_PAL = {"h": "#8d99ae", "f": "#f2c9a1", "e": "#1a1026", "c": "#c1121f", "a": "#5c677d",
            "b": "#e9b44c", "g": "#e9b44c", "k": "#3d2b1f", "s": "#edf2f4"}
CAT_TOP = """
t...........b.b.
t...........bbb.
.t.........bbyby
.ttbbbbbbbbbbbbb
...bbbbbbbbbbbb.
...bbbbbbbbbbb..""".split()
CAT_A = CAT_TOP + "..bb.b....bb.b.. .b....b..b....b.".split()
CAT_B = CAT_TOP + "....bb...bb..... .....bb.bb......".split()
CAT_PAL = {"b": "#8b5fbf", "t": "#8b5fbf", "y": "#ffd166"}
BAT_UP = "b.......b bb.....bb bbb.b.bbb .bbbbbbb. ...bbb... ....b....".split()
BAT_DN = "......... ....b.... .bbbbbbb. bbbbbbbbb bb..b..bb b.......b".split()

COMMON = """
@keyframes a{0%,49.9%{opacity:1}50%,to{opacity:0}}
@keyframes b{0%,49.9%{opacity:0}50%,to{opacity:1}}
.fa{animation:a .36s linear infinite}.fb{animation:b .36s linear infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.fb{opacity:0}}
"""


def frames(a, b, pal, s, dur=None):
    st = f' style="animation-duration:{dur}s"' if dur else ""
    return f'<g class="fa"{st}>{sprite(a, pal, s)}</g><g class="fb"{st}>{sprite(b, pal, s)}</g>'


def tower(x, w, h, spire):
    """Torre com agulha em degraus; coordenadas em blocos de 5px a partir do chão."""
    g = GROUND // 5
    px = [(x + i, g - j - 1) for i in range(w) for j in range(h)]
    for j in range(spire):
        half = max(0.5, w / 2 * (1 - j / spire))
        px += [(x + i, g - h - j - 1) for i in range(w) if abs(i + .5 - w / 2) <= half]
    return px


def skyline(rng):
    shapes, windows, x = [], [], 1
    while x < W // 5 - 16:
        w = rng.choice([7, 9, 11])
        h, spire = rng.randint(9, 19), rng.randint(8, 15)
        nave = rng.randint(5, 9)
        shapes += tower(x, w, h, spire) + tower(x + w, nave, rng.randint(5, 9), 3)
        for _ in range(2):
            windows.append((x + w // 2, GROUND // 5 - rng.randint(4, h - 2)))
        x += w + nave + rng.randint(1, 5)
    body = f'<path fill="#241338" d="{path(shapes, 5)}"/>'
    for i, (wx, wy) in enumerate(windows):
        body += (f'<path class="w" style="animation-delay:-{i * .7:.1f}s" fill="#ffb347" '
                 f'd="M{wx * 5} {wy * 5}h5v10h-5z"/>')
    return body


def graves(rng):
    g, px = GROUND // 5, []
    for x in range(4, W // 5 - 8, 15):
        x += rng.randint(0, 5)
        kind = rng.randint(0, 2)
        if kind == 0:    # cruz
            px += [(x + 1, g - j) for j in range(1, 8)] + [(x, g - 6), (x + 2, g - 6)]
        elif kind == 1:  # lápide
            px += [(x + i, g - j) for i in range(5) for j in range(1, 6)] + [(x + i, g - 6) for i in (1, 2, 3)]
        else:            # grade
            px += [(x + i, g - j) for i in (0, 2, 4, 6) for j in range(1, 6)] + [(x + i, g - 3) for i in range(7)]
    return f'<path fill="#150b22" d="{path(px, 5)}"/>'


def loop(content, cls):
    return f'<g class="{cls}">{content}<g transform="translate({W})">{content}</g></g>'


def typing(phrases, x, y, s, slot=4):
    """Máquina de escrever: cada frase ocupa um intervalo do ciclo."""
    total, out = slot * len(phrases), ""
    for n, p in enumerate(phrases):
        times, vals = [0.0], [0]
        for i in range(1, len(p) + 1):
            times.append((n * slot + .2 + 1.5 * i / len(p)) / total)
            vals.append(i * 6 * s)
        if n < len(phrases) - 1:
            times.append((n + 1) * slot / total)
            vals.append(0)
        kt = ";".join(f"{t:.4f}" for t in times)
        attrs = f'keyTimes="{kt}" dur="{total}s" calcMode="discrete" repeatCount="indefinite"'
        out += (f'<clipPath id="t{n}"><rect x="{x}" y="{y - 12}" width="0" height="50">'
                f'<animate attributeName="width" values="{";".join(map(str, vals))}" {attrs}/></rect></clipPath>'
                f'<path clip-path="url(#t{n})" fill="#f4e9ff" d="{text(p, s, x, y)}"/>')
    return out


def banner():
    rng = random.Random(7)
    stars = "".join(
        f'<rect class="st" style="animation-delay:-{rng.random() * 4:.1f}s" x="{rng.randrange(0, W, 5)}" '
        f'y="{rng.randrange(0, 210, 5)}" width="{(z := rng.choice([2, 2, 3, 4]))}" height="{z}" fill="#fff"/>'
        for _ in range(70))
    moon = [(x, y) for x in range(-13, 13) for y in range(-13, 13) if (x + .5) ** 2 + (y + .5) ** 2 < 165]
    craters = [(-6, -4), (-5, -4), (-6, -3), (-5, -3), (-4, -3), (3, 4), (4, 4), (5, 4), (4, 5), (5, 5), (3, -7), (4, -7),
               (-4, 6), (-3, 6), (-3, 7), (6, -2), (7, -2), (7, -1)]
    bats = ""
    for i, (y, dur, s) in enumerate([(70, 15, 3), (130, 21, 2), (40, 26, 2), (175, 18, 3)]):
        bats += (f'<g class="bat" style="animation-duration:{dur}s;animation-delay:-{i * 5}s">'
                 f'<g class="bob" transform="translate(0 0)"><g transform="translate(0 {y})">'
                 f'{frames(BAT_UP, BAT_DN, {"b": "#0d0616"}, s, .3)}</g></g></g>')
    embers = "".join(
        f'<rect class="em" style="animation-duration:{rng.uniform(4, 9):.1f}s;animation-delay:-{rng.random() * 9:.1f}s" '
        f'x="{rng.randrange(0, W, 5)}" y="{GROUND}" width="4" height="4" fill="{rng.choice(["#ff6b35", "#ffb347", "#c1121f"])}"/>'
        for _ in range(26))
    tiles = [(x, y) for x in range(200) for y in range(2, 10) if rng.random() < .09]
    grass = [(x, 0) for x in range(200) if rng.random() < .55]
    ground = (f'<rect y="{GROUND}" width="{W + 1}" height="{H - GROUND}" fill="#0d0616"/>'
              f'<rect y="{GROUND}" width="{W + 1}" height="5" fill="#5a2a6e"/>'
              f'<path fill="#8a3f8f" d="{path(grass, 5, 0, GROUND)}"/><path fill="#2a1640" d="{path(tiles, 5, 0, GROUND)}"/>')
    title = text("RAUL DUQUE", 10, 60, 62)
    phrases = ["CRIADOR DE JOGOS", "DESENVOLVEDOR MOBILE", "DESENVOLVEDOR WEB", "FORMADO EM SISTEMAS DE INFORMAÇÃO"]
    css = COMMON + """
@keyframes s{to{transform:translateX(-1000px)}}
.far{animation:s 60s linear infinite}.near{animation:s 14s linear infinite}.gr{animation:s 7s linear infinite}
@keyframes tw{50%{opacity:.15}}.st{animation:tw 4s ease-in-out infinite}
@keyframes wi{0%,60%,72%,to{opacity:1}66%{opacity:.35}}.w{animation:wi 5s steps(4) infinite}
@keyframes fly{from{transform:translateX(1040px)}to{transform:translateX(-60px)}}.bat{animation:fly 15s linear infinite}
@keyframes bob{50%{transform:translateY(16px)}}.bob{animation:bob 2.6s ease-in-out infinite}
@keyframes em{0%{transform:none;opacity:0}15%{opacity:1}to{transform:translate(-90px,-260px);opacity:0}}.em{opacity:0;animation:em 6s linear infinite}
@keyframes gl{50%{opacity:.55}}.gl{animation:gl 5s ease-in-out infinite}
@keyframes hop{50%{transform:translateY(-4px)}}.hop{animation:hop .36s steps(2) infinite}
@keyframes sh{0%,55%{transform:translateX(-250px)}85%,to{transform:translateX(900px)}}.sh{transform:translateX(-250px);animation:sh 6s ease-in-out infinite}
"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Raul Duque">
<title>Raul Duque: criador de jogos, desenvolvedor mobile e web</title><style>{css}</style>
<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0b0618"/><stop offset=".6" stop-color="#2d1246"/><stop offset="1" stop-color="#7a1f4b"/></linearGradient>
<linearGradient id="ti" x2="0" y2="1"><stop stop-color="#ffe29a"/><stop offset=".55" stop-color="#ff8c42"/><stop offset="1" stop-color="#d7263d"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#ffd9c0" stop-opacity=".55"/><stop offset="1" stop-color="#ffd9c0" stop-opacity="0"/></radialGradient>
<clipPath id="fr"><rect width="{W}" height="{H}" rx="14"/></clipPath><clipPath id="tc"><path d="{title}"/></clipPath></defs>
<g clip-path="url(#fr)" shape-rendering="crispEdges"><rect width="{W}" height="{H}" fill="url(#sky)"/>{stars}
<circle class="gl" cx="830" cy="115" r="150" fill="url(#halo)"/>
<path fill="#ffe8d6" d="{path(moon, 5, 830, 115)}"/><path fill="#e8bfa8" d="{path(craters, 5, 830, 115)}"/>
{loop(skyline(rng), "far")}{bats}{loop(graves(rng), "near")}{loop(ground, "gr")}
<path fill="#0b0618" opacity=".8" transform="translate(5 6)" d="{title}"/><path fill="url(#ti)" d="{title}"/>
<g clip-path="url(#tc)"><path class="sh" fill="#fff" opacity=".75" d="M40 50h50l-30 95h-50z"/></g>
{typing(phrases, 62, 165, 3)}
<g transform="translate(330 {GROUND - 70})"><g class="hop">{frames(HERO_A, HERO_B, HERO_PAL, 5)}</g></g>
<g transform="translate(225 {GROUND - 32})">{frames(CAT_A, CAT_B, CAT_PAL, 4, .28)}</g>{embers}</g></svg>'''


# ---------- cartões dos projetos ----------
SWORD = """
.............ww.
............www.
...........wwg..
..........wwg...
.........wwg....
........wwg.....
.......wwg......
.y....wwg.......
.yy..wwg........
..yywwg.........
...yyg..........
...ryy..........
..rr.yy.........
.rr...y.........
yr..............
yy..............""".split()
CASTLE = """
.......r........
.......rrr......
.......rrrr.....
.......s........
.....s.s.s......
.....sssss......
.....sskss......
s.s..sssss..s.s.
sss..sssss..sss.
sks.sssssss.sks.
sssssssssssssss.
sssssssssssssss.
ssssssyyyssssss.
sssssyyyyysssss.
sssssyyyyysssss.
sssssyyyyysssss.""".split()
CAT = """
................
..b.........b...
..bb.......bb...
..bpb.....bpb...
..bbbbbbbbbbb...
..bbbbbbbbbbb...
.bbbyybbbyybbb..
.bbbykbbbykbbb..
.bbbbbbbbbbbbb..
w.bbbbbpbbbbb.w.
.wwbbbbbbbbbww..
...bbbbbbbbb....
....bbbbbbb.....
....rrrrrrr.....
.......y........
................""".split()


def card(name, title, tag, tagcolor, lines, icon, extra=""):
    css = COMMON + f"""
@keyframes fl{{50%{{transform:translateY(-6px)}}}}.fl{{animation:fl 3s ease-in-out infinite}}
@keyframes da{{to{{stroke-dashoffset:-1256}}}}.da{{animation:da 9s linear infinite}}
@keyframes bl{{0%,90%,to{{opacity:0}}92%,97%{{opacity:1}}}}.bl{{opacity:0;animation:bl 4s linear infinite}}
@keyframes sp{{0%,to{{opacity:0;transform:scale(.2)}}50%{{opacity:1;transform:scale(1)}}}}.sp{{transform-box:fill-box;transform-origin:center;animation:sp 2.4s ease-in-out infinite}}
text{{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}{extra}"""
    desc = "".join(f'<text x="146" y="{76 + i * 23}" font-size="16" fill="#d9c9ec">{l}</text>' for i, l in enumerate(lines))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 176" role="img" aria-label="{title}"><title>{title}</title><style>{css}</style>
<defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="#1b0e2b"/><stop offset="1" stop-color="#341548"/></linearGradient></defs>
<rect x="2" y="2" width="486" height="172" rx="12" fill="url(#g)" stroke="#5a2a6e" stroke-width="2"/>
<rect class="da" x="2" y="2" width="486" height="172" rx="12" fill="none" stroke="{tagcolor}" stroke-width="3" stroke-dasharray="180 1076"/>
<rect x="18" y="32" width="112" height="112" rx="8" fill="#0d0616"/><g shape-rendering="crispEdges">{icon}
<path fill="#ffcf70" d="{text(title, 3, 146, 30)}"/></g>{desc}
<rect x="146" y="146" width="10" height="10" fill="{tagcolor}"/><text x="163" y="156" font-size="14" fill="#fff">{tag}</text></svg>'''
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")


def spark(x, y, delay, c="#fff"):
    return (f'<path class="sp" style="animation-delay:{delay}s" fill="{c}" '
            f'd="M{x} {y - 9}h3v6h6v3h-6v6h-3v-6h-6v-3h6z"/>')


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "banner.svg").write_text(banner(), encoding="utf-8")
    at = '<g transform="translate(26 40)"><g class="{}">{}</g></g>'
    sword = sprite(SWORD, {"w": "#edf2f4", "g": "#8d99ae", "y": "#e9b44c", "r": "#c1121f"}, 6)
    card("andvarion", "ANDVARION", "C++17 · raylib", "#f34b7d",
         ["Action RPG gótico em pixel art.", "Sangue, magia e 12 feitiços", "sob uma catedral em ruínas."],
         at.format("fl", sword) + spark(108, 56, 0) + spark(56, 100, -1.2, "#ff6b6b"))
    flag = at.format("", sprite(CASTLE, {"s": "#7d6b99", "k": "#ffb347", "y": "#2a1640", "r": "#c1121f"}, 6))
    card("dark-castle", "DARK CASTLE RPG", "Rust · Bevy", "#dea584",
         ["Metroidvania 2D com golpes por", "sequência de botões, no estilo", "dos jogos de luta."],
         flag + spark(44, 60, 0, "#ffb347") + spark(110, 58, -.8, "#ffb347") + spark(76, 132, -1.6, "#ff6b35"))
    pal = {"b": "#6b4a94", "p": "#ff8fab", "y": "#ffd166", "k": "#120a1f", "w": "#cbb8e0", "r": "#c1121f"}
    lids = "M24 36h12v12h-12zM54 36h12v12h-12z"
    card("catlenight", "CATLENIGHT", "Godot · GDScript", "#478cbf",
         ["Metroidvania gótico em 2.5D,", "com um prólogo jogável e um", "guardião no trono."],
         at.format("fl", sprite(CAT, pal, 6) + f'<path class="bl" fill="#6b4a94" d="{lids}"/>'))
    page = ('<path fill="#f4e9ff" d="M34 44h80v88h-80z"/><path fill="#cbb8e0" d="M40 104h32v22h-32zM78 104h30v22h-30z"/>'
            '<path fill="#fff" stroke="#120a1f" stroke-width="3" d="M42 52h64v36h-40l-10 11v-11h-14z"/>')
    cycle = ('<g class="fa" style="animation-duration:3.6s"><text x="74" y="77" text-anchor="middle" font-size="19" '
             'font-weight="700" fill="#120a1f">안녕!</text></g><g class="fb" style="animation-duration:3.6s">'
             f'<path fill="#c1121f" d="{text("OI!", 3, 49, 60)}"/></g>')
    card("translate-img", "MCP TRANSLATE IMG", "Python · OCR offline", "#4b8bbe",
         ["Traduz mangás, manhwas e HQs", "no próprio PC, preservando a", "arte original."], page + cycle)


if __name__ == "__main__":
    main()
