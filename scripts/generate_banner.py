"""Generate original theme-aware, animated SVG banners from a portrait photo.

Usage: python scripts/generate_banner.py path/to/photo.jpg
Optional crop: --crop LEFT TOP RIGHT BOTTOM (e.g. from a screenshot).
The source photo is never copied into assets.
"""
from argparse import ArgumentParser
from pathlib import Path
from html import escape
import json
import base64
from io import BytesIO
from PIL import Image, ImageOps, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
COLS, ROWS = 76, 57
GLYPHS = "0123456789ABCDEF"
THEMES = {
    "dark": dict(bg="#141017", panel="#201722", edge="#473645", primary="#fff1e8",
                 muted="#c9b9c6", accent="#e6a7c3", second="#d9ccd9", low="#514050",
                 colors=["#45364b","#77586f","#a67c93","#ce9fb1","#ebc0bf","#fae1cf","#fff4e4"]),
    "light": dict(bg="#f8f0ed", panel="#f0e3e4", edge="#cbb0bb", primary="#301e2a",
                  muted="#65475a", accent="#8b3e63", second="#503a51", low="#d4b5c4",
                  colors=["#f6e4e4","#dcbec9","#ba90a3","#956881","#6d3e57","#4b283e","#291a2a"]),
}

def portrait_grid(photo, silhouette=None, invert=False):
    # Use the entire cropped photo: cells compensate for the shape of monospaced glyphs.
    photo = photo.convert("RGB").resize((COLS, ROWS), Image.Resampling.LANCZOS)
    gray = ImageOps.autocontrast(ImageOps.grayscale(photo), cutoff=1)
    gray = ImageEnhance.Sharpness(gray).enhance(1.18)
    if invert: gray = ImageOps.invert(gray)
    mask = Image.new("L", (COLS, ROWS), 255 if silhouette is None else 0)
    if silhouette:
        ImageDraw.Draw(mask).polygon([(round(x*(COLS-1)), round(y*(ROWS-1))) for x,y in silhouette], fill=255)
    rows = []
    for r in range(ROWS):
        items = []
        for c in range(COLS):
            if not mask.getpixel((c,r)): continue
            v = gray.getpixel((c,r))/255
            n = (r*7+c*3+round(v*15))%len(GLYPHS)
            items.append((c, GLYPHS[n], min(6, round(v*6))))
        rows.append(items)
    return rows

def svg(rows, t, overlay=None):
    # Put the high-resolution ASCII portrait in a framed scan panel.
    # Font-safe, no embedded photograph, no scripts or external assets.
    art = []
    for r, row in enumerate(rows):
        for c, ch, color in row:
            x=634+c*3.05
            y=59+r*4.42
            art.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t["colors"][color]}">{escape(ch)}</text>')
    art="".join(art)
    # Optional hybrid: source character is shown clearly, then briefly turns into ASCII.
    avatar_clip = """<clipPath id="avatarClip"><path d="M111 37 C137 35 157 50 165 77 C171 89 171 108 169 120 L163 133 C163 148 167 159 174 171 C186 176 193 189 202 207 C212 227 220 243 219 255 C218 267 207 273 195 274 L30 274 C15 274 3 268 3 255 C4 238 13 215 24 197 C31 184 40 179 48 171 C52 158 55 145 56 134 C52 128 52 119 53 106 C52 84 61 62 77 49 C87 41 99 37 111 37Z"/></clipPath>""" if overlay else ""
    original_avatar = f"""<g opacity="1">
     <g transform="translate(634 16) scale(1.035)" clip-path="url(#avatarClip)"><image x="0" y="0" width="241" height="301" href="{overlay}" xlink:href="{overlay}"/></g>
     <animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="0;.50;.60;.80;.90;1" dur="10s" repeatCount="indefinite"/>
    </g>""" if overlay else ""
    ascii_animation = '<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.50;.60;.80;.90;1" dur="10s" repeatCount="indefinite"/>' if overlay else ""
    ascii_opacity = "0" if overlay else "1"
    b,p,e,a,m,s,l = (t[k] for k in ("bg","primary","edge","accent","muted","second","low"))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="960" height="358" viewBox="0 0 960 358" role="img" aria-labelledby="title desc">
<title id="title">Darlene Escobar — The Pri Universe</title>
<desc id="desc">Computer Science student at UTEC, interested in AI, backend engineering and cloud. Burgundy interface with a hexadecimal character-art portrait.</desc>
<defs>
 <linearGradient id="bg" x2="1" y2="1"><stop stop-color="{b}"/><stop offset="1" stop-color="{t['panel']}"/></linearGradient>
 <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{e}" stroke-width=".5" opacity=".42"/></pattern>
 {avatar_clip}
 <clipPath id="portraitClip"><rect x="578" y="49" width="354" height="262" rx="8"/></clipPath>
 <radialGradient id="glow"><stop stop-color="{a}" stop-opacity=".19"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
</defs>
<rect x="1" y="1" width="958" height="356" rx="18" fill="url(#bg)" stroke="{e}" stroke-width="2"/>
<rect x="12" y="12" width="936" height="334" rx="10" fill="url(#grid)" opacity=".65"/>
<circle cx="751" cy="180" r="187" fill="url(#glow)"/>
<path d="M26 44H934 M26 321H934" stroke="{e}"/>
<g font-family="monospace" font-size="11" fill="{m}">
 <text x="29" y="32" letter-spacing="1.5">PRI://UNIVERSE</text>
 <text x="931" y="32" text-anchor="end" letter-spacing="1">PERU · UTEC</text>
 <text x="29" y="338">DEV_PRI4  /  COMPUTER SCIENCE</text>
 <text x="931" y="338" text-anchor="end">BUILD. LEARN. REPEAT.</text>
</g>
<g transform="translate(43 76)">
 <path d="M0 2h9v9H0z" fill="{a}"/>
 <text x="19" y="11" font-family="monospace" font-size="13" fill="{a}" letter-spacing="1.1">HELLO, WORLD!</text>
 <text x="0" y="77" font-family="sans-serif" font-weight="700" font-size="64" fill="{p}" letter-spacing="-2.6">Darlene</text>
 <text x="0" y="137" font-family="sans-serif" font-weight="700" font-size="64" fill="{a}" letter-spacing="-2.6">Escobar.</text>
 <text x="1" y="169" font-family="monospace" font-size="19" fill="{s}">CS student &amp; software developer</text>
 <text x="1" y="196" font-family="sans-serif" font-size="17" fill="{m}">Building technology for real-world problems.</text>
 <g font-family="monospace" font-size="12" fill="{p}">
  <rect x="0" y="210" width="106" height="27" rx="4" fill="{t['panel']}" stroke="{e}"/><text x="12" y="227">AI / ML</text>
  <rect x="114" y="210" width="107" height="27" rx="4" fill="{t['panel']}" stroke="{e}"/><text x="126" y="227">BACKEND</text>
  <rect x="229" y="210" width="93" height="27" rx="4" fill="{t['panel']}" stroke="{e}"/><text x="241" y="227">CLOUD</text>
  <rect x="335" y="217" width="8" height="13" fill="{a}"><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.45;.5;.95;1" dur="1.25s" repeatCount="indefinite"/></rect>
 </g>
</g>
<g>
 <rect x="565" y="49" width="369" height="263" rx="10" fill="{t['panel']}" stroke="{e}"/>
 <circle cx="750" cy="178" r="125" stroke="{a}" stroke-opacity=".2" fill="none" stroke-dasharray="2 6"/>
 <path d="M592 129h25m-12-12v24M889 215h25m-12-12v24" fill="none" stroke="{a}" stroke-opacity=".55"/>
 <path d="M578 69V56H591 M908 56H921V69 M578 291V304H591 M908 304H921V291" fill="none" stroke="{a}" stroke-width="1.3" opacity=".8"/>
 {original_avatar}
 <g opacity="{ascii_opacity}" font-family="monospace" font-size="5.4" font-weight="bold">{art}{ascii_animation}</g>
 <g clip-path="url(#portraitClip)">
  <rect x="570" y="49" width="365" height="8" fill="{a}" opacity=".09"><animate attributeName="y" from="50" to="305" dur="5.2s" repeatCount="indefinite"/></rect>
  <rect x="570" y="49" width="365" height="1" fill="{a}" opacity=".65"><animate attributeName="y" from="50" to="305" dur="5.2s" repeatCount="indefinite"/></rect>
 </g>

</g>
</svg>'''

if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("--crop", type=int, nargs=4)
    parser.add_argument("--silhouette", type=json.loads, help="Optional normalized x,y polygon after cropping")
    parser.add_argument("--avatar-overlay", action="store_true", help="Blend the supplied 241x301 avatar with ASCII using its original silhouette")
    args=parser.parse_args()
    photo=ImageOps.exif_transpose(Image.open(args.photo))
    overlay=None
    if args.avatar_overlay:
        if photo.size != (241,301): parser.error("--avatar-overlay requires the original 241x301 mascot artwork")
        buf=BytesIO()
        photo.save(buf,format="PNG")
        overlay="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode("ascii")
    if args.crop: photo=photo.crop(tuple(args.crop))
    (ROOT/"assets").mkdir(exist_ok=True)
    for name,t in THEMES.items():
        (ROOT/"assets"/f"banner-{name}.svg").write_text(svg(portrait_grid(photo,args.silhouette,invert=(name=="light")),t,overlay),encoding="utf-8")
