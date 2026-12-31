#!/usr/bin/env python3
"""
Profile README generator: "Tapestry Folio" — Counted Cross-Stitch Pattern Book Edition
Inspired by vintage medieval fantasy counted cross-stitch embroidery charts:
10x10 numbered graph grids, DMC thread color keys & floss bobbins, backstitch
outlines, asymmetric open-folio spread, animated sewing-needle journey sampler,
and 2x3 wide landscape character plates — each project featuring its own bespoke
cross-stitch character illustration. Reads central data from ../../profile-data.json.
"""
import base64
import html
import io
import json
import math
import re
import textwrap
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
ART = ROOT / "art"
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
DATA = json.loads((REPO_ROOT / "profile-data.json").read_text(encoding="utf-8"))

FULL_NAME = DATA["profile"]["name"]
FIRST_NAME = DATA["profile"]["first_name"]
HANDLE = DATA["profile"]["handle"]
ROLE = DATA["profile"]["role"].upper()
GITHUB = DATA["links"]["github"]
LINKEDIN = DATA["links"]["linkedin"]
PORTFOLIO = DATA["links"]["portfolio"]
PORTFOLIO_DISPLAY = DATA["links"]["portfolio_display"]
PILLARS = DATA["pillars"]
TAGLINE = DATA["profile"]["tagline_lines"]
ABOUT = " ".join(DATA["profile"]["about"])
FACTS = DATA["profile"]["facts"]
FOCUS = DATA["profile"]["focus"]
STATUS = DATA["profile"].get("status", "Open to opportunities")
LOCATION = DATA["profile"].get("location", "Morocco")
SKILLS = [(s["name"], s["short"], s["category"]) for s in DATA["skills"]]
PROJECTS = DATA["projects"]

JOURNEY = [
    ("C / C++", "Systems", "S", "#5B8A5E"),
    ("Python", "Backend & AI", "L", "#D8B454"),
    ("TypeScript", "Web & Tools", "P", "#6B89A0"),
    ("Docker", "Infrastructure", "D", "#9B7B86"),
    ("Linux", "DevOps", "T", "#5E8B8A"),
]

# DMC thread metadata for the 12 skills (symbol, DMC code, medieval tapestry hue)
DMC_SKILLS = [
    ("S", "310", "#4A5965"),  # C / C++
    ("L", "699", "#4F8456"),  # Python
    ("♦", "725", "#D4AC48"),  # JavaScript
    ("P", "334", "#5F839E"),  # TypeScript
    ("♣", "518", "#4B868C"),  # React
    ("B", "3799", "#5C5660"),  # Next.js
    ("▲", "501", "#3D6E52"),  # Django
    ("↑", "3812", "#478A7B"),  # FastAPI
    ("J", "798", "#587099"),  # PostgreSQL
    ("T", "807", "#538691"),  # Docker
    ("⊗", "413", "#7E726C"),  # Linux
    ("→", "3853", "#B56A48"),  # Git
]

# 6 pure-vector counted cross-stitch typographic sampler plate specs
# (plate_no, motif_subtitle, lines, dmc_symbol, dmc_code, main_hex, shadow_hex, accent_hex, border_style)
PROJECT_PLATES = {
    "leetresume": (
        "PLATE I",
        "SAMPLER · DMC #699",
        ("LEET", "RESUME"),
        "S",
        "699",
        "#5B8A5E",
        "#2F4F35",
        "#D8B454",
        "diamond",
    ),
    "fastdl": (
        "PLATE II",
        "SAMPLER · DMC #725",
        ("FAST", "DL"),
        "L",
        "725",
        "#CFA542",
        "#7D5E1E",
        "#5B8A5E",
        "chevron",
    ),
    "lazy-equation": (
        "PLATE III",
        "SAMPLER · DMC #334",
        ("LAZY", "EQUATION"),
        "P",
        "334",
        "#5D83A1",
        "#324D63",
        "#D8B454",
        "stars",
    ),
    "nashirtech": (
        "PLATE IV",
        "SAMPLER · DMC #902",
        ("NASHIR", "TECH"),
        "B",
        "902",
        "#9A6B7A",
        "#5A3A45",
        "#D8B454",
        "stepped",
    ),
    "maghrebdata": (
        "PLATE V",
        "SAMPLER · DMC #3853",
        ("MAGHREB", "DATA"),
        "♦",
        "3853",
        "#B97A45",
        "#6E4422",
        "#538691",
        "khatam",
    ),
    "chemify": (
        "PLATE VI",
        "SAMPLER · DMC #3812",
        ("CHEMIFY",),
        "♣",
        "3812",
        "#488C7B",
        "#255449",
        "#D8B454",
        "hex",
    ),
}

# Crisp 5x7 / variable-width counted cross-stitch alphabet (uppercase A-Z)
STITCH_FONT = {
    "A": ["0110", "1001", "1001", "1111", "1001", "1001", "1001"],
    "B": ["1110", "1001", "1001", "1110", "1001", "1001", "1110"],
    "C": ["0111", "1000", "1000", "1000", "1000", "1000", "0111"],
    "D": ["1110", "1001", "1001", "1001", "1001", "1001", "1110"],
    "E": ["1111", "1000", "1000", "1110", "1000", "1000", "1111"],
    "F": ["1111", "1000", "1000", "1110", "1000", "1000", "1000"],
    "G": ["0111", "1000", "1000", "1011", "1001", "1001", "0111"],
    "H": ["1001", "1001", "1001", "1111", "1001", "1001", "1001"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "J": ["0011", "0001", "0001", "0001", "1001", "1001", "0110"],
    "K": ["1001", "1001", "1010", "1100", "1010", "1001", "1001"],
    "L": ["1000", "1000", "1000", "1000", "1000", "1000", "1111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["1001", "1101", "1101", "1011", "1011", "1001", "1001"],
    "O": ["0110", "1001", "1001", "1001", "1001", "1001", "0110"],
    "P": ["1110", "1001", "1001", "1110", "1000", "1000", "1000"],
    "Q": ["0110", "1001", "1001", "1001", "1011", "1001", "0111"],
    "R": ["1110", "1001", "1001", "1110", "1010", "1001", "1001"],
    "S": ["0111", "1000", "1000", "0110", "0001", "0001", "1110"],
    "T": ["111", "010", "010", "010", "010", "010", "010"],
    "U": ["1001", "1001", "1001", "1001", "1001", "1001", "0110"],
    "V": ["1001", "1001", "1001", "1001", "1001", "0110", "0110"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["1001", "1001", "0110", "0110", "0110", "1001", "1001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["1111", "0001", "0010", "0100", "1000", "1000", "1111"],
}

SERIF = "Georgia,'Iowan Old Style','Palatino Linotype','DejaVu Serif',serif"
SANS = "'Trebuchet MS','Segoe UI',Verdana,'DejaVu Sans',sans-serif"
MONO = "'JetBrains Mono','SF Mono',SFMono-Regular,Consolas,Menlo,monospace"

THEMES = {
    "dark": dict(
        mode="dark",
        bg="#11161A",
        bg2="#171F24",
        card="#192127",
        card2="#1F2A31",
        mat="#141B20",
        ink="#EFE9D8",
        soft="#B6C0C5",
        muted="#7D8D96",
        grid="#25323B",
        grid10="#3A4E5B",
        border="#4D616E",
        stitch="#DFC066",
        emerald="#66A672",
        ochre="#E2BF62",
        slate="#86AAC4",
        plum="#B48292",
        stone="#A69992",
        live="#5DE6A4",
        paper_tint="#E6D9BE",
        paper_tint_op="0.16",
        bobbin="#222C34",
        bobbin_edge="#546875",
        pill="#12181D",
        shadow="0.46",
    ),
    "light": dict(
        mode="light",
        bg="#F6F1E5",
        bg2="#ECE4D3",
        card="#FCF9F2",
        card2="#F2EBD9",
        mat="#EFE8D7",
        ink="#1F252A",
        soft="#4C565E",
        muted="#788086",
        grid="#DFD7C5",
        grid10="#B7AD9A",
        border="#6D767E",
        stitch="#A87E25",
        emerald="#3C7348",
        ochre="#B58724",
        slate="#496B84",
        plum="#845263",
        stone="#7A6D66",
        live="#168253",
        paper_tint="#F7F0DF",
        paper_tint_op="0.06",
        bobbin="#F3EBDA",
        bobbin_edge="#9D927E",
        pill="#F0E8D7",
        shadow="0.12",
    ),
}

CSS = """
.a{animation-timing-function:ease-in-out;animation-iteration-count:infinite}
.kb{transform-box:fill-box;transform-origin:50% 48%;animation-name:kb;animation-duration:26s;animation-direction:alternate}
.pbreath{transform-box:fill-box;transform-origin:50% 50%;animation-name:pbreath;animation-duration:20s;animation-direction:alternate}
.stitch-flow{animation-name:stitch-flow;animation-duration:4.8s;animation-timing-function:linear}
.stitch-slow{animation-name:stitch-slow;animation-duration:12s;animation-timing-function:linear}
.needle-run{animation-name:needle-run;animation-duration:9s;animation-timing-function:ease-in-out}
.twinkle{transform-box:fill-box;transform-origin:center;animation-name:twinkle;animation-duration:3.8s;animation-direction:alternate}
.sheen{animation-name:sheen;animation-duration:7.2s;animation-timing-function:ease-in-out}
.bobbin-sheen{animation-name:bobbin-sheen;animation-duration:6s;animation-timing-function:ease-in-out}
.swatch-wave{animation-name:swatch-wave;animation-duration:4.6s;animation-direction:alternate}
.pulse-dot{animation-name:pulse-dot;animation-duration:2.1s;animation-direction:alternate}
.pulse-ring{transform-box:fill-box;transform-origin:center;animation-name:pulse-ring;animation-duration:2.1s;animation-timing-function:ease-out}
.xspark{transform-box:fill-box;transform-origin:center;animation-name:xspark;animation-duration:4.4s;animation-direction:alternate}
.stitch-lit{animation-name:stitch-lit;animation-duration:3.6s;animation-direction:alternate}
.thread-glide{animation-name:thread-glide;animation-duration:4.6s;animation-timing-function:ease-in-out}
@keyframes kb{0%{transform:scale(1) translateY(0px)}100%{transform:scale(1.045) translateY(-4px)}}
@keyframes pbreath{0%{transform:scale(1)}100%{transform:scale(1.04)}}
@keyframes stitch-flow{to{stroke-dashoffset:-36}}
@keyframes stitch-slow{to{stroke-dashoffset:-64}}
@keyframes needle-run{0%{transform:translateX(0px) translateY(0px)}25%{transform:translateX(175px) translateY(-4px)}50%{transform:translateX(350px) translateY(2px)}75%{transform:translateX(525px) translateY(-4px)}100%{transform:translateX(700px) translateY(0px)}}
@keyframes twinkle{0%{opacity:.28;transform:scale(.7)}60%{opacity:1;transform:scale(1.12)}100%{opacity:.35;transform:scale(.8)}}
@keyframes sheen{0%,62%{transform:translateX(-340px)}90%,100%{transform:translateX(360px)}}
@keyframes bobbin-sheen{0%,64%{transform:translateX(-220px)}94%,100%{transform:translateX(320px)}}
@keyframes swatch-wave{0%{opacity:.78}100%{opacity:1}}
@keyframes pulse-dot{0%{opacity:1}100%{opacity:.4}}
@keyframes pulse-ring{0%{opacity:.85;transform:scale(.85)}100%{opacity:0;transform:scale(2.4)}}
@keyframes xspark{0%{opacity:.25;transform:scale(.75) rotate(0deg)}50%{opacity:1;transform:scale(1.1) rotate(90deg)}100%{opacity:.3;transform:scale(.8) rotate(180deg)}}
@keyframes stitch-lit{0%{opacity:.74}50%{opacity:1}100%{opacity:.82}}
@keyframes thread-glide{0%{opacity:0;transform:translateX(0px)}18%{opacity:1}82%{opacity:1}100%{opacity:0;transform:translateX(132px)}}
@media (prefers-reduced-motion: reduce){.a{animation:none!important}}
"""


def esc(s):
    return html.escape(str(s), quote=False)


def b64_img(path: Path, size=None, crop=None, q=84):
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    if size:
        im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def svg(W, H, body, title, desc, defs="", animated=True):
    style = f"<style>{CSS}</style>" if animated else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title><desc>{esc(desc)}</desc><defs>{defs}</defs>{style}{body}</svg>"
    )


def save(name, theme, content):
    content = re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)", "&amp;", content)
    (ASSETS / f"{name}-{theme}.svg").write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Cross-Stitch Chart & Embroidery Pattern Primitives
# ---------------------------------------------------------------------------
def aida_grid_defs(T, sid):
    """Authentic 1x1 fine Aida stitch grid + bold 10x10 major pattern chart lines."""
    return (
        f'<linearGradient id="{sid}bg" x1="0" y1="0" x2="0.15" y2="1">'
        f'<stop offset="0" stop-color="{T["bg"]}"/>'
        f'<stop offset="1" stop-color="{T["bg2"]}"/>'
        f"</linearGradient>"
        f'<pattern id="{sid}g1" width="10" height="10" patternUnits="userSpaceOnUse">'
        f'<path d="M10,0 L0,0 0,10" fill="none" stroke="{T["grid"]}" stroke-width="0.6"/>'
        f"</pattern>"
        f'<pattern id="{sid}g10" width="100" height="100" patternUnits="userSpaceOnUse">'
        f'<rect width="100" height="100" fill="url(#{sid}g1)"/>'
        f'<path d="M100,0 L0,0 0,100" fill="none" stroke="{T["grid10"]}" stroke-width="1.05" opacity=".7"/>'
        f"</pattern>"
        f'<linearGradient id="{sid}sheen" x1="0" y1="0" x2="1" y2="0.2">'
        f'<stop offset="0" stop-color="{T["ochre"]}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="{T["ochre"]}" stop-opacity="{0.22 if T["mode"] == "dark" else 0.25}"/>'
        f'<stop offset="1" stop-color="{T["ochre"]}" stop-opacity="0"/>'
        f"</linearGradient>"
    )


def chart_canvas(T, W, H, sid):
    """Graph-paper chart background with subtle 10x10 grid and stitched outer border."""
    return (
        f'<rect width="{W}" height="{H}" rx="6" fill="url(#{sid}bg)"/>'
        f'<rect width="{W}" height="{H}" rx="6" fill="url(#{sid}g10)" opacity="{0.65 if T["mode"] == "dark" else 0.72}"/>'
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="5" fill="none" stroke="{T["border"]}" stroke-width="1.4"/>'
        f'<rect x="6" y="6" width="{W - 12}" height="{H - 12}" rx="3" fill="none" stroke="{T["stitch"]}" stroke-width="1" stroke-dasharray="5 4" opacity=".6"/>'
    )


def x_stitch(x, y, s, color, sw=1.4, op=1.0):
    """Single crisp geometric cross-stitch (X) centered at (x, y)."""
    r = s / 2.0
    return (
        f'<path d="M{x - r:.1f},{y - r:.1f} L{x + r:.1f},{y + r:.1f} '
        f'M{x + r:.1f},{y - r:.1f} L{x - r:.1f},{y + r:.1f}" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'
    )


def stitch_sparkle(x, y, s, color, delay=0.0):
    """Animated glowing cross-stitch sparkle."""
    r = s / 2.0
    return (
        f'<g transform="translate({x:.1f},{y:.1f})">'
        f'<g class="xspark a" style="animation-delay:{delay:.1f}s">'
        f'<path d="M{-r:.1f},{-r:.1f} L{r:.1f},{r:.1f} M{r:.1f},{-r:.1f} L{-r:.1f},{r:.1f}" '
        f'stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<circle cx="0" cy="0" r="1.4" fill="{color}"/>'
        f"</g></g>"
    )


def stitch_border_strip(T, x0, x1, y, step=12):
    """Horizontal row of alternating heirloom tapestry cross-stitches."""
    colors = [T["emerald"], T["ochre"], T["slate"], T["plum"]]
    out = []
    n = int((x1 - x0) / step)
    off = (x1 - x0 - n * step) / 2 + step / 2
    for i in range(n):
        cx = x0 + off + i * step
        out.append(x_stitch(cx, y, 5.8, colors[i % 4], sw=1.35, op=0.88))
    return "".join(out)


def dmc_cell(x, y, size, bg, sym, ink="#14191D", border="#1F252A"):
    """Authentic single counted cross-stitch symbol square (like S, L, P, D, ♦)."""
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="2" '
        f'fill="{bg}" stroke="{border}" stroke-width="0.9"/>'
        f'<text x="{x + size / 2:.1f}" y="{y + size * 0.72:.1f}" text-anchor="middle" '
        f'font-family="{MONO}" font-size="{size * 0.62:.1f}" font-weight="700" fill="{ink}">{esc(sym)}</text>'
    )


def stitch_floret(T, cx, cy, s=5):
    """Tiny 5-stitch medieval cross-stitch corner rosette."""
    return (
        x_stitch(cx, cy, s, T["ochre"], 1.4)
        + x_stitch(cx - s - 1, cy, s * 0.85, T["emerald"], 1.2)
        + x_stitch(cx + s + 1, cy, s * 0.85, T["emerald"], 1.2)
        + x_stitch(cx, cy - s - 1, s * 0.85, T["slate"], 1.2)
        + x_stitch(cx, cy + s + 1, s * 0.85, T["plum"], 1.2)
    )


def sewing_needle(T, x, y):
    """Miniature silver embroidery needle with golden thread eye."""
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate(-18)">'
        f'<path d="M-24,0 L16,-2.2 L26,0 L16,2.2 Z" fill="#D8E0E6" stroke="#475560" stroke-width="0.7"/>'
        f'<ellipse cx="-16" cy="0" rx="4.2" ry="1.1" fill="{T["bg"]}" stroke="#475560" stroke-width="0.5"/>'
        f'<path d="M-19,0 C-30,-8 -38,6 -52,0" fill="none" stroke="{T["ochre"]}" stroke-width="1.8" stroke-linecap="round"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# 1. HERO: COUNTED CROSS-STITCH PATTERN FOLIO MASTHEAD (900 x 560)
# ---------------------------------------------------------------------------
def hero(T, hero_img):
    W, H = 900, 560
    defs = aida_grid_defs(T, "h")
    # Left chart plate coordinates
    px, py, pw, ph = 42, 62, 376, 456
    defs += (
        f'<clipPath id="hchart"><rect x="{px + 6}" y="{py + 6}" width="{pw - 12}" height="{ph - 12}" rx="2"/></clipPath>'
        f'<radialGradient id="hglaze" cx=".5" cy=".45" r=".65">'
        f'<stop offset="0.65" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#091014" stop-opacity="{0.28 if T["mode"] == "dark" else 0.08}"/>'
        f"</radialGradient>"
    )

    s = [chart_canvas(T, W, H, "h")]

    # Vintage Pattern Book Header Bar (nodding directly to Page 2 / :-) / (3) in reference!)
    s.append(f'<text x="20" y="26" font-family="{MONO}" font-size="10.5" fill="{T["muted"]}">Page 1</text>')
    s.append(
        f'<text x="450" y="26" text-anchor="middle" font-family="{MONO}" font-size="10.5" letter-spacing="1.4" fill="{T["soft"]}">'
        f'COUNTED CROSS-STITCH FOLIO  ·  14-CT AIDA  ·  {esc(HANDLE.upper())}</text>'
    )
    s.append(f'<text x="880" y="26" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{T["muted"]}">:-)   (1)</text>')
    s.append(f'<line x1="16" y1="35" x2="884" y2="35" stroke="{T["grid10"]}" stroke-width="1"/>')

    # Coordinate rulers along top & left of the hero chart plate
    for i, num in enumerate((80, 90, 100, 110, 120, 130, 140)):
        rx = px + 26 + i * 54
        s.append(f'<text x="{rx}" y="{py - 7}" text-anchor="middle" font-family="{MONO}" font-size="9" fill="{T["muted"]}">{num}</text>')
        if num == 110:
            s.append(f'<polygon points="{rx - 4},{py - 4} {rx + 4},{py - 4} {rx},{py + 1}" fill="{T["stitch"]}"/>')
    for i, num in enumerate((10, 20, 30, 40, 50, 60, 70, 80)):
        ry = py + 34 + i * 55
        s.append(f'<text x="{px - 7}" y="{ry + 3}" text-anchor="end" font-family="{MONO}" font-size="9" fill="{T["muted"]}">{num}</text>')
        if num == 40:
            s.append(f'<polygon points="{px - 4},{ry - 4} {px - 4},{ry + 4} {px + 1},{ry}" fill="{T["stitch"]}"/>')

    # Left: Dragon & Castle Counted Cross-Stitch Chart Plate
    s.append(f'<rect x="{px + 4}" y="{py + 4}" width="{pw}" height="{ph}" rx="3" fill="#000" opacity="{T["shadow"]}"/>')
    s.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="3" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.6"/>')
    s.append(
        f'<g clip-path="url(#hchart)">'
        f'<image class="kb a" href="{hero_img}" x="{px + 6}" y="{py + 6}" width="{pw - 12}" height="{ph - 12}" preserveAspectRatio="xMidYMid slice"/>'
        f'<rect x="{px + 6}" y="{py + 6}" width="{pw - 12}" height="{ph - 12}" fill="{T["paper_tint"]}" opacity="{T["paper_tint_op"]}" style="mix-blend-mode:multiply"/>'
        f'<rect x="{px + 6}" y="{py + 6}" width="{pw - 12}" height="{ph - 12}" fill="url(#hglaze)"/>'
        f'<rect class="sheen a" x="{px}" y="{py - 30}" width="110" height="{ph + 60}" transform="skewX(-18)" fill="url(#hsheen)"/>'
        f"</g>"
    )
    # Crisp stitched inner registration frame + animated glowing stitches
    s.append(
        f'<rect x="{px + 6}" y="{py + 6}" width="{pw - 12}" height="{ph - 12}" rx="2" '
        f'fill="none" stroke="{T["stitch"]}" stroke-width="1.2" stroke-dasharray="6 4" class="stitch-slow a"/>'
    )
    s.append(stitch_sparkle(px + 258, py + 158, 9, T["ochre"], delay=-0.4))
    s.append(stitch_sparkle(px + 142, py + 106, 8, T["ochre"], delay=-2.1))
    s.append(stitch_sparkle(px + 332, py + 82, 7.5, T["emerald"], delay=-1.3))
    s.append(
        f'<text x="{px + pw / 2:.1f}" y="{py + ph + 16}" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{T["muted"]}">'
        f'FIG. 00  ·  DRAGON &amp; CITADEL MASTER CHART  (90 × 100 STITCHES)</text>'
    )

    # --- RIGHT COLUMN: MASTER PATTERN LEGEND & IDENTITY PLATE ---
    lx = 446
    lw = 428
    # Top stitched identity plaque
    s.append(
        f'<rect x="{lx}" y="{py}" width="{lw}" height="170" rx="4" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.3"/>'
    )
    s.append(
        f'<rect x="{lx + 5}" y="{py + 5}" width="{lw - 10}" height="160" rx="2" fill="none" stroke="{T["stitch"]}" stroke-width="0.8" stroke-dasharray="4 3" opacity=".65"/>'
    )
    s.append(stitch_floret(T, lx + 20, py + 20, 4.5))
    s.append(stitch_floret(T, lx + lw - 20, py + 20, 4.5))

    s.append(
        f'<text x="{lx + lw / 2:.1f}" y="{py + 28}" text-anchor="middle" font-family="{MONO}" font-size="10.2" letter-spacing="2.4" fill="{T["stitch"]}">'
        f'PATTERN DESIGNER  ·  FOLIO NO. 09</text>'
    )
    s.append(
        f'<text x="{lx + lw / 2:.1f}" y="{py + 78}" text-anchor="middle" font-family="{SERIF}" font-size="33" font-weight="700" letter-spacing="0.2" fill="{T["ink"]}">'
        f'{esc(FULL_NAME)}</text>'
    )
    # Role ribbon stitched inside identity plaque
    s.append(
        f'<rect x="{lx + 54}" y="{py + 96}" width="{lw - 108}" height="28" rx="14" fill="{T["pill"]}" stroke="{T["emerald"]}" stroke-width="1.1"/>'
    )
    s.append(
        f'<text x="{lx + lw / 2:.1f}" y="{py + 114}" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="3.2" fill="{T["emerald"]}">'
        f'{esc(ROLE)}</text>'
    )
    # Pulsing availability stitch badge
    s.append(f'<circle class="pulse-ring a" cx="{lx + 104}" cy="{py + 146}" r="3.8" fill="none" stroke="{T["live"]}" stroke-width="1.1"/>')
    s.append(f'<circle class="pulse-dot a" cx="{lx + 104}" cy="{py + 146}" r="3.2" fill="{T["live"]}"/>')
    s.append(
        f'<text x="{lx + 116}" y="{py + 149.5}" font-family="{MONO}" font-size="10.5" fill="{T["soft"]}">'
        f'{esc(STATUS)}  ·  {esc(LOCATION)}</text>'
    )

    # Middle Right: AUTHENTIC DMC THREAD LEGEND (Pillars & Craft Domains)
    ky = py + 184
    s.append(
        f'<rect x="{lx}" y="{ky}" width="{lw}" height="156" rx="4" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.2"/>'
    )
    s.append(f'<rect x="{lx}" y="{ky}" width="{lw}" height="26" rx="4" fill="{T["mat"]}"/>')
    s.append(f'<line x1="{lx}" y1="{ky + 26}" x2="{lx + lw}" y2="{ky + 26}" stroke="{T["border"]}" stroke-width="1"/>')
    s.append(
        f'<text x="{lx + 14}" y="{ky + 17}" font-family="{MONO}" font-size="9.8" font-weight="700" letter-spacing="1.4" fill="{T["stitch"]}">'
        f'SYM   DMC     CORE THREADS &amp; PILLARS</text>'
    )
    s.append(
        f'<text x="{lx + lw - 14}" y="{ky + 17}" text-anchor="end" font-family="{MONO}" font-size="9.2" fill="{T["muted"]}">STRANDS</text>'
    )

    legend_rows = [
        ("♦", "699", T["emerald"], "AI & Intelligent Software", "2 str."),
        ("▲", "725", T["ochre"], "Mathematics & Algorithms", "2 str."),
        ("♣", "334", T["slate"], "Systems, Backend & DevOps", "2 str."),
        ("★", "902", T["plum"], "Newest Technologies & Tools", "1 str."),
    ]
    for i, (sym, dmc, col, label, strd) in enumerate(legend_rows):
        ry = ky + 36 + i * 29
        s.append(dmc_cell(lx + 14, ry, 20, col, sym, ink="#12171B", border=T["ink"]))
        s.append(f'<text x="{lx + 46}" y="{ry + 14}" font-family="{MONO}" font-size="10.8" fill="{T["muted"]}">#{dmc}</text>')
        s.append(f'<text x="{lx + 92}" y="{ry + 14}" font-family="{SERIF}" font-size="13.5" fill="{T["ink"]}">{esc(label)}</text>')
        s.append(
            f'<line x1="{lx + 308}" y1="{ry + 10}" x2="{lx + 364}" y2="{ry + 10}" '
            f'stroke="{col}" stroke-width="2.4" stroke-dasharray="4 3" class="stitch-flow a" style="animation-delay:{-i * 0.6:.1f}s"/>'
        )
        s.append(f'<text x="{lx + lw - 14}" y="{ry + 14}" text-anchor="end" font-family="{MONO}" font-size="9.6" fill="{T["muted"]}">{strd}</text>')

    # Bottom Right: Stitched Designer's Motto & Tagline Note
    ny = ky + 170
    s.append(
        f'<rect x="{lx}" y="{ny}" width="{lw}" height="102" rx="4" fill="{T["card2"]}" stroke="{T["border"]}" stroke-width="1.2"/>'
    )
    s.append(f'<rect x="{lx}" y="{ny}" width="5" height="102" rx="2" fill="{T["ochre"]}"/>')
    s.append(
        f'<text x="{lx + 18}" y="{ny + 22}" font-family="{MONO}" font-size="9.5" font-weight="700" letter-spacing="1.4" fill="{T["stitch"]}">'
        f'STITCHER\'S NOTE</text>'
    )
    for i, line in enumerate(TAGLINE):
        s.append(f'<text x="{lx + 18}" y="{ny + 45 + i * 20}" font-family="{SERIF}" font-size="13.8" font-style="italic" fill="{T["ink"]}">{esc(line)}</text>')

    # Decorative cross-stitch sampler strip at very bottom of hero
    s.append(stitch_border_strip(T, 20, W - 20, H - 18, step=14))

    return svg(W, H, "".join(s), f"{FULL_NAME} — Cross-Stitch Pattern Folio", "Medieval counted cross-stitch dragon and castle pattern sheet profile header.", defs)


# ---------------------------------------------------------------------------
# 2. FLOSS BOBBIN LINK TAGS (3 Wide Horizontal Cards: 288 x 54 each)
# ---------------------------------------------------------------------------
def bobbin_btn(T, label, sub, sym, color, dmc, delay=0.0):
    W, H = 288, 54
    # Authentic notched embroidery floss bobbin silhouette
    body = (
        f"M14,4 H{W - 14} L{W - 4},14 V20 L{W - 10},27 L{W - 4},34 V40 L{W - 14},{H - 4} "
        f"H14 L4,40 V34 L10,27 L4,20 V14 Z"
    )
    defs = (
        f'<clipPath id="bb"><path d="{body}"/></clipPath>'
        f'<linearGradient id="bs" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{T["ochre"]}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="{T["ochre"]}" stop-opacity=".28"/>'
        f'<stop offset="1" stop-color="{T["ochre"]}" stop-opacity="0"/>'
        f"</linearGradient>"
    )
    # Wound silk thread band on left side of bobbin
    strands = "".join(
        f'<line x1="{22 + i * 5.2:.1f}" y1="4" x2="{22 + i * 5.2:.1f}" y2="{H - 4}" stroke="{color}" stroke-width="3.6" opacity="{0.92 if i % 2 == 0 else 0.72}"/>'
        for i in range(9)
    )
    s = [
        f'<path d="{body}" fill="{T["bobbin"]}" stroke="{T["bobbin_edge"]}" stroke-width="1.5" stroke-linejoin="round"/>',
        f'<g clip-path="url(#bb)">{strands}',
        f'<rect class="bobbin-sheen a" style="animation-delay:{delay:.1f}s" x="0" y="0" width="76" height="{H}" transform="skewX(-18)" fill="url(#bs)"/>',
        f"</g>",
        # Hanging hole on far left of bobbin
        f'<circle cx="13" cy="27" r="3.5" fill="{T["bg"]}" stroke="{T["bobbin_edge"]}" stroke-width="1"/>',
        # DMC symbol badge centered on wound thread
        dmc_cell(33, 17, 20, T["card"], sym, ink=T["ink"], border=T["ink"]),
        # Right text area
        f'<text x="78" y="24" font-family="{SERIF}" font-size="15.5" font-weight="700" fill="{T["ink"]}">{esc(label)}</text>',
        f'<text x="78" y="40" font-family="{MONO}" font-size="10" fill="{T["soft"]}">{esc(sub)}</text>',
        f'<text x="{W - 20}" y="23" text-anchor="end" font-family="{MONO}" font-size="8.8" fill="{T["muted"]}">DMC {dmc}</text>',
        f'<text x="{W - 20}" y="40" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{T["stitch"]}">↗</text>',
    ]
    return svg(W, H, "".join(s), f"{label} ({sub})", f"Embroidery floss bobbin linking to {label}", defs, animated=True)


# ---------------------------------------------------------------------------
# 3A. LEFT FOLIO PAGE: PATTERN NOTES & ORIGIN (524 x 436 — 58% width)
# ---------------------------------------------------------------------------
def about_folio(T):
    W, H = 524, 436
    defs = aida_grid_defs(T, "af")
    s = [chart_canvas(T, W, H, "af")]

    # Header bar
    s.append(f'<text x="20" y="26" font-family="{MONO}" font-size="10" fill="{T["muted"]}">Page 2  ·  PATTERN NOTES</text>')
    s.append(f'<text x="{W - 20}" y="26" text-anchor="end" font-family="{MONO}" font-size="10" fill="{T["stitch"]}">[ABOUT]</text>')
    s.append(f'<line x1="16" y1="35" x2="{W - 16}" y2="35" stroke="{T["grid10"]}" stroke-width="1"/>')

    # Decorative stitched title header
    s.append(stitch_floret(T, 34, 64, 5))
    s.append(f'<text x="56" y="71" font-family="{SERIF}" font-size="25" font-weight="700" fill="{T["ink"]}">About the Craft</text>')
    s.append(f'<line x1="22" y1="88" x2="{W - 22}" y2="88" stroke="{T["stitch"]}" stroke-width="1.1" stroke-dasharray="4 3" opacity=".7"/>')

    # About bio inside stitched reading card
    s.append(f'<rect x="22" y="102" width="{W - 44}" height="126" rx="4" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.1"/>')
    lines = textwrap.wrap(ABOUT, 54)
    for i, ln in enumerate(lines[:5]):
        s.append(f'<text x="38" y="{128 + i * 22}" font-family="{SERIF}" font-size="14.2" fill="{T["ink"]}">{esc(ln)}</text>')

    # Background / Education / Origin ledger box
    s.append(f'<rect x="22" y="242" width="{W - 44}" height="120" rx="4" fill="{T["card2"]}" stroke="{T["border"]}" stroke-width="1.1"/>')
    s.append(f'<rect x="22" y="242" width="5" height="120" rx="2" fill="{T["emerald"]}"/>')
    s.append(f'<text x="38" y="264" font-family="{MONO}" font-size="9.6" font-weight="700" letter-spacing="1.4" fill="{T["emerald"]}">ORIGIN &amp; TRAINING</text>')
    fact_lines = textwrap.wrap(FACTS, 56)
    for i, ln in enumerate(fact_lines[:3]):
        s.append(f'<text x="38" y="{286 + i * 19}" font-family="{SANS}" font-size="12.2" fill="{T["soft"]}">{esc(ln)}</text>')
    # Focus pill inside box
    s.append(
        f'<rect x="38" y="328" width="{W - 88}" height="24" rx="12" fill="{T["pill"]}" stroke="{T["stitch"]}" stroke-width="0.9"/>'
    )
    s.append(
        f'<text x="52" y="343.5" font-family="{MONO}" font-size="10.6" font-weight="700" fill="{T["stitch"]}">'
        f'✦  FOCUS:  {esc(FOCUS)}</text>'
    )

    # Bottom decorative woven sampler strip with animated needle stitch progress
    s.append(f'<text x="24" y="388" font-family="{MONO}" font-size="9.2" fill="{T["muted"]}">STITCH GAUGE:  SYSTEMS · AI · WEB · MATHEMATICS</text>')
    s.append(f'<line x1="24" y1="402" x2="{W - 24}" y2="402" stroke="{T["grid10"]}" stroke-width="1.2"/>')
    s.append(f'<line class="stitch-flow a" x1="24" y1="402" x2="{W - 24}" y2="402" stroke="{T["ochre"]}" stroke-width="2.4" stroke-dasharray="6 6"/>')
    s.append(stitch_border_strip(T, 22, W - 22, H - 18, step=14))

    return svg(W, H, "".join(s), "About Solayman — Pattern Notes", "About section styled as an open cross-stitch pattern folio page.", defs)


# ---------------------------------------------------------------------------
# 3B. RIGHT FOLIO PAGE: DMC EMBROIDERY FLOSS ORGANIZER CARD (364 x 436 — 40.5% width)
# ---------------------------------------------------------------------------
def skills_floss(T):
    W, H = 364, 436
    defs = aida_grid_defs(T, "sf")
    s = [chart_canvas(T, W, H, "sf")]

    # Header bar
    s.append(f'<text x="18" y="26" font-family="{MONO}" font-size="10" fill="{T["muted"]}">Page 3  ·  THREAD PALETTE</text>')
    s.append(f'<text x="{W - 18}" y="26" text-anchor="end" font-family="{MONO}" font-size="10" fill="{T["stitch"]}">[12 SKILLS]</text>')
    s.append(f'<line x1="16" y1="35" x2="{W - 16}" y2="35" stroke="{T["grid10"]}" stroke-width="1"/>')

    # Organizer card inner panel
    s.append(f'<rect x="18" y="48" width="{W - 36}" height="352" rx="4" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.2"/>')
    s.append(f'<rect x="18" y="48" width="{W - 36}" height="28" rx="4" fill="{T["mat"]}"/>')
    s.append(f'<line x1="18" y1="76" x2="{W - 18}" y2="76" stroke="{T["border"]}" stroke-width="1"/>')
    s.append(f'<text x="32" y="66" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{T["stitch"]}">DMC FLOSS ORGANIZER</text>')
    s.append(f'<text x="{W - 32}" y="66" text-anchor="end" font-family="{MONO}" font-size="9" fill="{T["muted"]}">6-STRAND</text>')

    # 2 columns x 6 rows of authentic wound floss swatches
    col_w = (W - 56) / 2
    for i, ((name, short, cat), (sym, dmc, col)) in enumerate(zip(SKILLS, DMC_SKILLS)):
        c = i % 2
        r = i // 2
        x = 28 + c * (col_w + 6)
        y = 88 + r * 50
        # Perforated swatch card slot
        s.append(
            f'<g class="swatch-wave a" style="animation-delay:{-i * 0.32:.2f}s">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{col_w - 4:.1f}" height="41" rx="4" fill="{T["card2"]}" stroke="{T["grid10"]}" stroke-width="0.9"/>'
            # Punch hole on left edge of organizer
            f'<circle cx="{x + 9:.1f}" cy="{y + 20.5:.1f}" r="3.2" fill="{T["bg"]}" stroke="{T["border"]}" stroke-width="0.8"/>'
            # Colored thread skein loop extending from punch hole
            f'<line x1="{x + 12:.1f}" y1="{y + 18:.1f}" x2="{x + 22:.1f}" y2="{y + 18:.1f}" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<line x1="{x + 12:.1f}" y1="{y + 23:.1f}" x2="{x + 22:.1f}" y2="{y + 23:.1f}" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>'
            # DMC symbol square
            + dmc_cell(x + 22, y + 10.5, 20, col, sym, ink="#F8F4EA", border=T["ink"])
            # Skill Name & DMC number
            + f'<text x="{x + 50:.1f}" y="{y + 19.5:.1f}" font-family="{SERIF}" font-size="13" font-weight="700" fill="{T["ink"]}">{esc(name)}</text>'
            + f'<text x="{x + 50:.1f}" y="{y + 33:.1f}" font-family="{MONO}" font-size="8.8" fill="{T["muted"]}">DMC #{dmc} · {esc(short)}</text>'
            + "</g>"
        )

    s.append(stitch_border_strip(T, 20, W - 20, H - 18, step=14))
    return svg(W, H, "".join(s), "Technologies and Skills — DMC Floss Organizer", "Twelve engineering skills displayed as DMC cross-stitch thread swatches.", defs)


# ---------------------------------------------------------------------------
# 4. HORIZONTAL ANIMATED BACKSTITCH JOURNEY SAMPLER (900 x 176)
# ---------------------------------------------------------------------------
def journey_ribbon(T):
    W, H = 900, 176
    defs = aida_grid_defs(T, "jr")
    s = [chart_canvas(T, W, H, "jr")]

    # Header label
    s.append(f'<text x="24" y="28" font-family="{MONO}" font-size="10.2" font-weight="700" letter-spacing="1.6" fill="{T["stitch"]}">STITCHING PATH  ·  ENGINEERING JOURNEY SAMPLER</text>')
    s.append(f'<text x="{W - 24}" y="28" text-anchor="end" font-family="{MONO}" font-size="9.6" fill="{T["muted"]}">BACKSTITCH RUN · 5 MILESTONES</text>')
    s.append(f'<line x1="20" y1="38" x2="{W - 20}" y2="38" stroke="{T["grid10"]}" stroke-width="1"/>')

    # Continuous backstitch track across the 5 milestones
    y_track = 94
    x_start, x_end = 96, 804
    s.append(f'<line x1="{x_start}" y1="{y_track}" x2="{x_end}" y2="{y_track}" stroke="{T["grid10"]}" stroke-width="2"/>')
    s.append(f'<line class="stitch-flow a" x1="{x_start}" y1="{y_track}" x2="{x_end}" y2="{y_track}" stroke="{T["ochre"]}" stroke-width="3" stroke-dasharray="8 6" stroke-linecap="round"/>')

    # Animated gliding embroidery needle stitching along the journey track
    s.append(f'<g class="needle-run a">{sewing_needle(T, x_start, y_track - 14)}</g>')

    # 5 Stitched Milestone Nodes
    step = (x_end - x_start) / (len(JOURNEY) - 1)
    for i, (lang, area, sym, col) in enumerate(JOURNEY):
        cx = x_start + i * step
        # Step number above track
        s.append(f'<text x="{cx:.1f}" y="58" text-anchor="middle" font-family="{MONO}" font-size="9" fill="{T["muted"]}">0{i + 1}</text>')
        # Stitched frame box on the track
        s.append(f'<rect x="{cx - 17:.1f}" y="{y_track - 17:.1f}" width="34" height="34" rx="5" fill="{T["card"]}" stroke="{T["stitch"]}" stroke-width="1.3"/>')
        s.append(dmc_cell(cx - 11, y_track - 11, 22, col, sym, ink="#FAF6EC", border=T["ink"]))
        # Language & Domain labels below track
        s.append(f'<text x="{cx:.1f}" y="132" text-anchor="middle" font-family="{SERIF}" font-size="15.5" font-weight="700" fill="{T["ink"]}">{esc(lang)}</text>')
        s.append(f'<text x="{cx:.1f}" y="150" text-anchor="middle" font-family="{MONO}" font-size="10.2" font-weight="700" fill="{col}">{esc(area)}</text>')

    return svg(W, H, "".join(s), "Engineering Journey Sampler", "Horizontal cross-stitch journey timeline with animated sewing needle.", defs)


# ---------------------------------------------------------------------------
# 5A. PROJECTS GALLERY TITLE BANNER (900 x 88)
# ---------------------------------------------------------------------------
def projects_title(T):
    W, H = 900, 88
    defs = aida_grid_defs(T, "pt")
    s = [chart_canvas(T, W, H, "pt")]
    s.append(stitch_floret(T, 38, 44, 5.5))
    s.append(stitch_floret(T, W - 38, 44, 5.5))
    s.append(
        f'<text x="64" y="42" font-family="{SERIF}" font-size="25" font-weight="700" fill="{T["ink"]}">The Pattern Samplers  ·  Live Projects</text>'
    )
    s.append(
        f'<text x="64" y="64" font-family="{MONO}" font-size="10.2" fill="{T["soft"]}">6 STITCHED TYPOGRAPHIC PLATES  ·  CLICK ANY PLATE TO OPEN LIVE DEPLOYMENT</text>'
    )
    s.append(
        f'<rect x="706" y="26" width="136" height="36" rx="4" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.1"/>'
    )
    s.append(f'<circle class="pulse-ring a" cx="726" cy="44" r="3.6" fill="none" stroke="{T["live"]}" stroke-width="1.1"/>')
    s.append(f'<circle class="pulse-dot a" cx="726" cy="44" r="3" fill="{T["live"]}"/>')
    s.append(f'<text x="738" y="48" font-family="{MONO}" font-size="10.8" font-weight="700" fill="{T["ink"]}">6 / 6 LIVE</text>')
    return svg(W, H, "".join(s), "The Pattern Bestiary — Live Projects", "Section header for six bespoke cross-stitch project plates.", defs)


# ---------------------------------------------------------------------------
# 5B. WIDE LANDSCAPE PROJECT PATTERN PLATES (440 x 252 each — Pure Cross-Stitch Name Samplers!)
# ---------------------------------------------------------------------------
def _word_cols(word):
    return sum(len(STITCH_FONT[ch][0]) for ch in word) + max(0, len(word) - 1)


def _render_stitch_cell(x, y, sz, fill, x_hi, x_lo, cls="", style=""):
    """Single tactile counted cross-stitch cell with diagonal X-thread texture."""
    pad = sz * 0.16
    attr = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return (
        f"<g{attr}{st}>"
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{sz:.1f}" height="{sz:.1f}" fill="{fill}"/>'
        f'<line x1="{x + pad:.1f}" y1="{y + pad:.1f}" x2="{x + sz - pad:.1f}" y2="{y + sz - pad:.1f}" '
        f'stroke="{x_lo}" stroke-width="{max(0.7, sz * 0.18):.2f}" stroke-linecap="round" opacity=".55"/>'
        f'<line x1="{x + sz - pad:.1f}" y1="{y + pad:.1f}" x2="{x + pad:.1f}" y2="{y + sz - pad:.1f}" '
        f'stroke="{x_hi}" stroke-width="{max(0.7, sz * 0.18):.2f}" stroke-linecap="round" opacity=".62"/>'
        f"</g>"
    )


def _sampler_border(style, bx, by, bw, bh, main_col, accent_col):
    """Unique medieval cross-stitch border ornament along top & bottom of each project sampler."""
    out = []
    step = 10.0
    n = int((bw - 18) / step)
    x0 = bx + (bw - n * step) / 2.0 + step / 2.0
    y_top = by + 13
    y_bot = by + bh - 13
    for y_row in (y_top, y_bot):
        for i in range(n):
            # Leave a clean carved corner slot for the top-left DMC badge & corner sparkles
            if y_row == y_top and (i < 2 or i >= n - 1):
                continue
            if y_row == y_bot and i == 0:
                continue
            cx = x0 + i * step
            if style == "diamond":
                c = accent_col if i % 2 == 0 else main_col
                out.append(x_stitch(cx, y_row, 4.6, c, 1.25))
                if i % 2 == 0:
                    out.append(x_stitch(cx, y_row - 4 if y_row == y_top else y_row + 4, 2.8, main_col, 1.0, 0.7))
            elif style == "chevron":
                dy = -2.4 if i % 2 == 0 else 2.4
                out.append(x_stitch(cx, y_row + dy, 4.4, main_col if i % 2 == 0 else accent_col, 1.25))
            elif style == "stars":
                c = accent_col if i % 3 == 0 else main_col
                out.append(x_stitch(cx, y_row, 5.0 if i % 3 == 0 else 3.4, c, 1.25))
            elif style == "stepped":
                dy = (i % 3 - 1) * 2.2
                out.append(x_stitch(cx, y_row + dy, 4.2, main_col if i % 2 == 0 else accent_col, 1.2))
            elif style == "khatam":
                c = accent_col if i % 2 == 0 else main_col
                out.append(x_stitch(cx, y_row, 4.8, c, 1.3))
                if i % 2 == 1:
                    out.append(f'<circle cx="{cx:.1f}" cy="{y_row:.1f}" r="1.4" fill="{accent_col}"/>')
            else:  # hex
                dy = -2.0 if i % 3 == 0 else (2.0 if i % 3 == 1 else 0.0)
                out.append(x_stitch(cx, y_row + dy, 4.4, main_col if i % 2 == 0 else accent_col, 1.25))
    return "".join(out)


def stitch_name_sampler(T, idx, ax, ay, aw, ah, lines, main_col, shadow_col, accent_col, border_style, sym, dmc_code):
    """Pure-vector animated counted cross-stitch typographic sampler for a project name."""
    ix, iy, iw, ih = ax + 4, ay + 4, aw - 8, ah - 8  # 192 x 192 chart viewport
    # Authentic vintage chart paper surface inside the frame (warm dark parchment in dark mode, crisp linen paper in light mode)
    paper_bg = "#151D22" if T["mode"] == "dark" else "#FCF9F0"
    g1_col = "#24313A" if T["mode"] == "dark" else "#DFD8C8"
    g10_col = "#394D5B" if T["mode"] == "dark" else "#9FA3A6"
    x_hi = "#FFF5D4" if T["mode"] == "dark" else "#FFFFFF"
    x_lo = "#0B1014" if T["mode"] == "dark" else "#1D2226"

    # Choose optimal stitch cell size so every project name fills the sampler boldly with clean margins
    max_cols = max(_word_cols(w) for w in lines)
    cell = min(7.4, (iw - 26.0) / max_cols)
    if len(lines) == 1:
        cell = min(6.2, (iw - 22.0) / max_cols)
    # Snap grid pitch to clean stitch size
    g_step = cell

    out = [
        f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="2" fill="{paper_bg}"/>',
    ]

    # Fine 1x1 stitch grid & bold 5x5 / 10x10 counted lines inside the chart viewport
    n_grid = int(iw / g_step) + 1
    for k in range(n_grid + 1):
        gx = ix + k * g_step
        gy = iy + k * g_step
        major = k % 5 == 0
        col = g10_col if major else g1_col
        sw = 0.85 if major else 0.45
        if gx <= ix + iw:
            out.append(f'<line x1="{gx:.1f}" y1="{iy}" x2="{gx:.1f}" y2="{iy + ih}" stroke="{col}" stroke-width="{sw}" opacity=".65"/>')
        if gy <= iy + ih:
            out.append(f'<line x1="{ix}" y1="{gy:.1f}" x2="{ix + iw}" y2="{gy:.1f}" stroke="{col}" stroke-width="{sw}" opacity=".65"/>')

    # Unique stitched top & bottom sampler borders
    out.append(_sampler_border(border_style, ix, iy, iw, ih, main_col, accent_col))

    # Render stitched project name lines with 3D drop-shadow stitches + staggered shimmer animation
    line_h = 7 * cell
    gap_y = cell * 3.4 if len(lines) == 2 else 0
    total_h = len(lines) * line_h + gap_y
    y_start = iy + (ih - total_h) / 2.0

    for li, word in enumerate(lines):
        w_cols = _word_cols(word)
        x_start = ix + (iw - w_cols * cell) / 2.0
        wy = y_start + li * (line_h + gap_y)
        # First pass: 1-stitch offset shadow thread for rich embroidered relief
        col_cursor = 0
        for ch in word:
            glyph = STITCH_FONT[ch]
            gw = len(glyph[0])
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        sx = x_start + (col_cursor + c) * cell + cell * 0.28
                        sy = wy + r * cell + cell * 0.28
                        out.append(
                            f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                            f'fill="{shadow_col}" opacity=".85"/>'
                        )
            col_cursor += gw + 1

        # Second pass: main embroidered cross-stitch cells with column-staggered wave glow
        col_cursor = 0
        for ch in word:
            glyph = STITCH_FONT[ch]
            gw = len(glyph[0])
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        px = x_start + (col_cursor + c) * cell
                        py = wy + r * cell
                        delay = -((col_cursor + c) * 0.14 + li * 0.55 + idx * 0.35)
                        fill_c = main_col if (li == 0 or len(lines) == 1) else accent_col
                        out.append(
                            _render_stitch_cell(
                                px,
                                py,
                                cell,
                                fill_c,
                                x_hi,
                                x_lo,
                                cls="stitch-lit a",
                                style=f"animation-delay:{delay:.2f}s",
                            )
                        )
            col_cursor += gw + 1

    # Animated backstitch divider thread + gliding golden stitch bead between lines (or below 1-line title)
    div_y = (y_start + line_h + gap_y / 2.0) if len(lines) == 2 else (y_start + line_h + 15.0)
    out.append(
        f'<line x1="{ix + 24}" y1="{div_y:.1f}" x2="{ix + iw - 24}" y2="{div_y:.1f}" '
        f'stroke="{g10_col}" stroke-width="1" opacity=".6"/>'
    )
    out.append(
        f'<line class="stitch-flow a" style="animation-delay:{-idx * 0.6:.1f}s" '
        f'x1="{ix + 24}" y1="{div_y:.1f}" x2="{ix + iw - 24}" y2="{div_y:.1f}" '
        f'stroke="{accent_col}" stroke-width="1.8" stroke-dasharray="5 5" stroke-linecap="round"/>'
    )
    out.append(
        f'<circle class="thread-glide a" style="animation-delay:{-idx * 0.75:.2f}s" '
        f'cx="{ix + 30}" cy="{div_y:.1f}" r="2.4" fill="{T["ochre"]}"/>'
    )

    # Subtle diagonal satin sheen sweeping across the sampler
    out.append(
        f'<rect class="sheen a" style="animation-delay:{-idx * 1.2:.1f}s;animation-duration:7.8s" '
        f'x="{ax}" y="{ay - 20}" width="66" height="{ah + 40}" transform="skewX(-18)" fill="url(#p{idx}sheen)"/>'
    )
    return "".join(out)


def project_plate(T, idx, proj):
    W, H = 440, 252
    plate_no, motif_sub, lines, sym, dmc_code, main_col, shadow_col, accent_col, border_style = PROJECT_PLATES[proj["id"]]
    defs = aida_grid_defs(T, f"p{idx}")

    # Left square cross-stitch typographic sampler window
    ax, ay, aw, ah = 16, 22, 200, 200
    defs += (
        f'<clipPath id="pc{idx}"><rect x="{ax + 4}" y="{ay + 4}" width="{aw - 8}" height="{ah - 8}" rx="2"/></clipPath>'
    )
    s = [chart_canvas(T, W, H, f"p{idx}")]

    # Subtle ruler ticks above left chart window
    for t_i, t_num in enumerate((10, 20, 30, 40)):
        tx = ax + 24 + t_i * 50
        s.append(f'<text x="{tx}" y="{ay - 5}" text-anchor="middle" font-family="{MONO}" font-size="7.8" fill="{T["muted"]}">{t_num}</text>')

    # Left: Pure-Vector Animated Cross-Stitch Project Name Sampler
    s.append(f'<rect x="{ax + 3}" y="{ay + 3}" width="{aw}" height="{ah}" rx="3" fill="#000" opacity="{T["shadow"]}"/>')
    s.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="3" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.4"/>')
    s.append(
        f'<g clip-path="url(#pc{idx})">'
        + stitch_name_sampler(T, idx, ax, ay, aw, ah, lines, main_col, shadow_col, accent_col, border_style, sym, dmc_code)
        + "</g>"
    )
    # Animated running backstitch border around the sampler window
    s.append(
        f'<rect class="stitch-slow a" style="animation-delay:{-idx * 1.1:.1f}s" x="{ax + 4}" y="{ay + 4}" width="{aw - 8}" height="{ah - 8}" rx="2" '
        f'fill="none" stroke="{main_col}" stroke-width="1.3" stroke-dasharray="5 3"/>'
    )
    # Corner DMC symbol badge & twinkling stitch sparkles
    s.append(dmc_cell(ax + 9, ay + 9, 20, main_col, sym, ink="#FAF6EC", border=T["ink"]))
    s.append(stitch_sparkle(ax + aw - 18, ay + 18, 7.5, accent_col, delay=-idx * 0.7))
    s.append(stitch_sparkle(ax + 18, ay + ah - 18, 6.2, main_col, delay=-idx * 0.9 - 1.4))

    # Caption under chart window
    s.append(
        f'<text x="{ax + aw / 2:.1f}" y="{ay + ah + 16}" text-anchor="middle" font-family="{MONO}" font-size="8.6" fill="{T["muted"]}">'
        f'{esc(plate_no)}  ·  {esc(motif_sub)}</text>'
    )

    # --- RIGHT HALF: PATTERN SPEC SHEET ---
    rx = 230
    rw = W - rx - 16
    accent = main_col

    # Top row: Category pill + Live beacon
    badge = proj.get("badge", "LIVE").upper()
    bw = max(62, len(badge) * 6.2 + 16)
    s.append(f'<rect x="{rx}" y="22" width="{bw:.0f}" height="20" rx="3" fill="{T["mat"]}" stroke="{accent}" stroke-width="1"/>')
    s.append(f'<text x="{rx + bw / 2:.1f}" y="35.2" text-anchor="middle" font-family="{MONO}" font-size="8.4" font-weight="700" fill="{accent}">{esc(badge)}</text>')

    s.append(f'<rect x="{W - 72}" y="22" width="56" height="20" rx="10" fill="{T["pill"]}" stroke="{T["live"]}" stroke-width="0.9"/>')
    s.append(f'<circle class="pulse-ring a" style="animation-delay:{-idx * 0.4:.1f}s" cx="{W - 60}" cy="32" r="2.8" fill="none" stroke="{T["live"]}" stroke-width="0.9"/>')
    s.append(f'<circle class="pulse-dot a" style="animation-delay:{-idx * 0.4:.1f}s" cx="{W - 60}" cy="32" r="2.5" fill="{T["live"]}"/>')
    s.append(f'<text x="{W - 51}" y="35.2" font-family="{MONO}" font-size="8.4" font-weight="700" fill="{T["ink"]}">LIVE</text>')

    # Project Title & stitched underline
    s.append(f'<text x="{rx}" y="74" font-family="{SERIF}" font-size="22" font-weight="700" fill="{T["ink"]}">{esc(proj["title"])}</text>')
    s.append(f'<line x1="{rx}" y1="86" x2="{rx + rw}" y2="86" stroke="{T["stitch"]}" stroke-width="1" stroke-dasharray="4 3" opacity=".75"/>')

    # Clean, complete editorial description (no stack tags, zero truncation)
    desc_lines = textwrap.wrap(proj["description"], 33)[:5]
    y_desc = 109 if len(desc_lines) <= 4 else 104
    lh = 19.5 if len(desc_lines) <= 4 else 17.5
    for i, ln in enumerate(desc_lines):
        s.append(f'<text x="{rx}" y="{y_desc + i * lh:.1f}" font-family="{SANS}" font-size="10.8" fill="{T["soft"]}">{esc(ln)}</text>')

    # Subtle stitched divider above bottom CTA
    s.append(f'<line x1="{rx}" y1="194" x2="{rx + rw}" y2="194" stroke="{T["grid10"]}" stroke-width="0.9" opacity=".8"/>')

    # Bottom Live Domain CTA Pill
    s.append(
        f'<rect x="{rx}" y="204" width="{rw}" height="30" rx="4" fill="{T["card"]}" stroke="{accent}" stroke-width="1.15"/>'
    )
    disp = proj["display_url"]
    if len(disp) > 30:
        disp_font = "7.7"
    elif len(disp) > 24:
        disp_font = "8.5"
    else:
        disp_font = "9.2"
    s.append(
        f'<text x="{rx + 9}" y="222.5" font-family="{MONO}" font-size="{disp_font}" fill="{T["ink"]}">{esc(disp)}</text>'
    )
    s.append(
        f'<text x="{rx + rw - 9}" y="222.5" text-anchor="end" font-family="{MONO}" font-size="10" font-weight="700" fill="{T["stitch"]}">↗</text>'
    )

    return svg(W, H, "".join(s), f'{proj["title"]} — Cross-Stitch Sampler Plate', f'{proj["title"]}: {proj["description"]}', defs, animated=True)


# ---------------------------------------------------------------------------
# 6. TRADITIONAL CROSS-STITCH SAMPLER FOOTER (900 x 232)
# ---------------------------------------------------------------------------
def footer(T):
    W, H = 900, 232
    defs = aida_grid_defs(T, "ft")
    s = [chart_canvas(T, W, H, "ft")]

    # Top & bottom cross-stitch tapestry border strips
    s.append(stitch_border_strip(T, 20, W - 20, 22, step=14))
    s.append(stitch_border_strip(T, 20, W - 20, H - 52, step=14))

    # Inner stitched embroidery hoop / sampler plaque
    s.append(f'<rect x="76" y="42" width="748" height="122" rx="4" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.3"/>')
    s.append(
        f'<rect class="stitch-slow a" x="84" y="50" width="732" height="106" rx="2" fill="none" stroke="{T["stitch"]}" stroke-width="1.1" stroke-dasharray="6 4"/>'
    )

    # Symmetrical stitched pixel-castle / diamond corner emblems
    for cx in (118, 782):
        s.append(stitch_floret(T, cx, 78, 5.5))
        s.append(stitch_floret(T, cx, 128, 5.5))
        s.append(dmc_cell(cx - 9, 94, 18, T["emerald"], "S", ink="#FAF6EC", border=T["ink"]))

    # Sampler Motto
    s.append(
        f'<text x="450" y="76" text-anchor="middle" font-family="{MONO}" font-size="9.8" letter-spacing="2.6" fill="{T["stitch"]}">'
        f'END OF PATTERN  ·  STITCHED WITH CARE</text>'
    )
    s.append(
        f'<text x="450" y="114" text-anchor="middle" font-family="{SERIF}" font-size="31" font-weight="700" letter-spacing="1.4" fill="{T["ink"]}">'
        f'Build  ·  Explore  ·  Understand</text>'
    )
    s.append(
        f'<text x="450" y="140" text-anchor="middle" font-family="{MONO}" font-size="11.2" letter-spacing="1.2" fill="{T["soft"]}">'
        f'Software Engineering  ·  Systems  ·  AI  ·  Mathematics</text>'
    )
    s.append(stitch_sparkle(250, 104, 8, T["ochre"], delay=-0.8))
    s.append(stitch_sparkle(650, 104, 8, T["ochre"], delay=-2.4))

    # Bottom pattern book colophon bar
    s.append(f'<rect x="1" y="{H - 36}" width="{W - 2}" height="35" rx="4" fill="{T["mat"]}"/>')
    s.append(f'<line x1="1" y1="{H - 36}" x2="{W - 1}" y2="{H - 36}" stroke="{T["border"]}" stroke-width="1"/>')
    s.append(f'<text x="24" y="{H - 14}" font-family="{MONO}" font-size="10" fill="{T["muted"]}">Page 4  ·  Tapestry Pattern Folio  ·  {esc(FULL_NAME)}</text>')
    s.append(f'<text x="{W - 24}" y="{H - 14}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{T["stitch"]}">{esc(PORTFOLIO_DISPLAY)}  ·  :-)   (4)</text>')

    return svg(W, H, "".join(s), "Tapestry Folio Footer", "Cross-stitch sampler footer.", defs)


def pic(name, alt, href=None, width="100%", inline=False):
    if inline:
        p = (
            f'<picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">'
            f'<img alt="{html.escape(alt)}" src="assets/{name}-dark.svg" width="{width}">'
            f'</picture>'
        )
        return f'<a href="{href}">{p}</a>' if href else p
    p = (
        f'<picture>\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">\n'
        f'  <img alt="{html.escape(alt)}" src="assets/{name}-dark.svg" width="{width}">\n'
        f'</picture>'
    )
    return f'<a href="{href}">\n{p}\n</a>' if href else p


def td(content, width):
    return f'  <td width="{width}" align="center" valign="middle">{content}</td>'


def main():
    for old in ASSETS.glob("*.svg"):
        old.unlink()

    hero_img = b64_img(ART / "hero-dragon-castle.jpg", size=(640, 820), crop=(0, 32, 736, 980), q=86)

    for th, T in THEMES.items():
        save("hero", th, hero(T, hero_img))
        save("btn-github", th, bobbin_btn(T, "GitHub", f"@{HANDLE}", "G", T["emerald"], "699", delay=0.0))
        save("btn-linkedin", th, bobbin_btn(T, "LinkedIn", "Connect on LinkedIn", "L", T["slate"], "334", delay=-1.8))
        save("btn-portfolio", th, bobbin_btn(T, "Portfolio", PORTFOLIO_DISPLAY, "P", T["ochre"], "725", delay=-3.6))
        save("about-folio", th, about_folio(T))
        save("skills-floss", th, skills_floss(T))
        save("journey-ribbon", th, journey_ribbon(T))
        save("projects-title", th, projects_title(T))
        save("footer", th, footer(T))
        for i, proj in enumerate(PROJECTS):
            save(f'card-{proj["id"]}', th, project_plate(T, i + 1, proj))

    plates = [
        pic(f'card-{p["id"]}', f'{p["title"]}: {p["description"]}', p["live_url"], "100%", inline=True)
        for p in PROJECTS
    ]

    md = [
        '<div align="center">',
        "",
        pic("hero", f"{FULL_NAME} — {ROLE.title()}. Counted cross-stitch dragon and castle pattern folio."),
        "",
        "</div>",
        "",
        "<table>",
        "<tr>",
        td(pic("btn-github", "GitHub profile", GITHUB, "100%", inline=True), "33.3%"),
        td(pic("btn-linkedin", "LinkedIn profile", LINKEDIN, "100%", inline=True), "33.3%"),
        td(pic("btn-portfolio", "Portfolio website", PORTFOLIO, "100%", inline=True), "33.3%"),
        "</tr>",
        "</table>",
        "",
        "<table>",
        "<tr>",
        td(pic("about-folio", "About Solayman — Pattern Notes", width="100%", inline=True), "59%"),
        td(pic("skills-floss", "Technologies and Skills — DMC Floss Organizer", width="100%", inline=True), "41%"),
        "</tr>",
        "</table>",
        "",
        '<div align="center">',
        "",
        pic("journey-ribbon", "Engineering Journey Cross-Stitch Sampler"),
        "",
        pic("projects-title", "The Pattern Bestiary — Selected Live Projects"),
        "",
        "</div>",
        "",
        "<table>",
        "<tr>",
        td(plates[0], "50%"),
        td(plates[1], "50%"),
        "</tr>",
        "<tr>",
        td(plates[2], "50%"),
        td(plates[3], "50%"),
        "</tr>",
        "<tr>",
        td(plates[4], "50%"),
        td(plates[5], "50%"),
        "</tr>",
        "</table>",
        "",
        '<div align="center">',
        "",
        pic("footer", "Build · Explore · Understand — Tapestry Pattern Folio"),
        "",
        f'<sub><a href="{PORTFOLIO}">{PORTFOLIO_DISPLAY}</a> &nbsp;·&nbsp; <a href="{LINKEDIN}">LinkedIn</a> &nbsp;·&nbsp; <a href="{GITHUB}">GitHub</a></sub>',
        "",
        "</div>",
        "",
    ]
    (ROOT / "README.md").write_text("\n".join(md), encoding="utf-8")
    print("[Tapestry Folio] Generated bespoke cross-stitch pattern folio assets & README.md")


if __name__ == "__main__":
    main()
