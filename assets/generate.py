# -*- coding: utf-8 -*-
"""Render the profile README panels as static SVG.

Usage:  python assets/generate.py [out_dir]

Reads <out_dir>/data.json (written by scripts/fetch_stats.py) and writes
galaxy.svg, projects.svg, languages.svg and connect.svg next to it. Also
refreshes the stats line in README.md between the STATS markers.
"""
import math, random, os, sys, json, io

OUT  = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.abspath(OUT))
os.makedirs(OUT, exist_ok=True)

with io.open(os.path.join(OUT, "data.json"), encoding="utf-8") as f:
    D = json.load(f)

UI   = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace"

BG_OUT = "#070b18"
WHITE  = "#ffffff"
BLUE   = "#6f8dff"
MUTED  = "#5b6a99"
TRACK  = "#2a3152"
ELL    = u"\u2026"
STAR   = u"\u2605"

def esc(s):
    return (u"%s" % s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def head(w,h):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'fill="none" role="img">' % (w,h,w,h))

DEFS = """
<defs>
  <linearGradient id="card" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#0c1026"/>
    <stop offset="55%" stop-color="#090d1c"/>
    <stop offset="100%" stop-color="#120d22"/>
  </linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#3b4bb0" stop-opacity="0.95"/>
    <stop offset="45%" stop-color="#2a3570" stop-opacity="0.55"/>
    <stop offset="100%" stop-color="#6b4bb0" stop-opacity="0.85"/>
  </linearGradient>
  <radialGradient id="core" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0.95"/>
    <stop offset="35%" stop-color="#a9c0ff" stop-opacity="0.45"/>
    <stop offset="100%" stop-color="#4d6bd8" stop-opacity="0"/>
  </radialGradient>
  <filter id="glow" x="-80%" y="-80%" width="260%" height="260%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
"""

# Motion lives entirely in CSS + SMIL so it survives being embedded as <img>
# in a README (scripts never run there). Reduced-motion users get stillness.
STYLE = """
<style>
  @keyframes tw   { 0%,100% { opacity: 1 }    50% { opacity: .18 } }
  @keyframes puls { 0%,100% { opacity: .82 }  50% { opacity: 1 } }
  @keyframes halo { 0%,100% { opacity: .55 }  50% { opacity: 1 } }
  .t0 { animation: tw 3.1s ease-in-out infinite }
  .t1 { animation: tw 4.3s ease-in-out infinite .7s }
  .t2 { animation: tw 2.6s ease-in-out infinite 1.4s }
  .t3 { animation: tw 5.2s ease-in-out infinite .3s }
  .t4 { animation: tw 3.8s ease-in-out infinite 2.1s }
  .t5 { animation: tw 6.1s ease-in-out infinite 1.1s }
  .core { animation: puls 6s ease-in-out infinite }
  .halo { animation: halo 4.5s ease-in-out infinite }
  @media (prefers-reduced-motion: reduce) {
    .t0,.t1,.t2,.t3,.t4,.t5,.core,.halo { animation: none }
  }
</style>
"""

def panel(x,y,w,h,r=18,fill="url(#card)",stroke="url(#edge)",sw=1.4):
    return ('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" stroke-width="%g"/>'
            % (x,y,w,h,r,fill,stroke,sw))

def text(x,y,s,size=13,fill=WHITE,weight="400",family=UI,anchor="start",ls=None,op=None):
    a = ' text-anchor="%s"' % anchor if anchor != "start" else ""
    l = ' letter-spacing="%g"' % ls if ls else ""
    o = ' opacity="%g"' % op if op else ""
    return ('<text x="%g" y="%g" font-family="%s" font-size="%g" font-weight="%s" fill="%s"%s%s%s>%s</text>'
            % (x,y,family,size,weight,fill,a,l,o,esc(s)))

def clip(s, n):
    s = u"%s" % s
    return s if len(s) <= n else s[:n-1].rstrip() + ELL

def wrap(s, width, lines):
    words, out, cur = (u"%s" % s).split(), [], u""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= width:
            cur = cand
        else:
            out.append(cur); cur = w
            if len(out) == lines: break
    if len(out) < lines and cur:
        out.append(cur)
    while len(out) < lines:
        out.append(u"")
    if len(" ".join(words)) > sum(len(x) for x in out) + lines - 1:
        out[-1] = clip(out[-1] + " " + ELL, width) if out[-1] else ELL
    return out[:lines]

LANGS  = D.get("languages", [])[:5]
REPOS  = D.get("repos", [])
LINKS  = D.get("links", [])

# ----------------------------------------------------------------- galaxy ---
def galaxy():
    W, H = 1000, 400
    CX, CY = 648, 196
    p = [head(W,H), DEFS, STYLE]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,BG_OUT))
    p.append(panel(1,1,W-2,H-2,20))
    p.append('<clipPath id="field"><rect x="2" y="2" width="%d" height="%d" rx="19"/></clipPath>' % (W-4,H-4))

    rnd = random.Random(20802)
    arm_cols = [l.get("color") or "#f97316" for l in LANGS[:3]] or ["#f97316"]
    while len(arm_cols) < 3:
        arm_cols.append("#58a6ff")
    weights = [150, 42, 34]

    # Stars are laid out in a circular frame around (0,0); the group below
    # squashes that frame into a disc, so the rotation reads as a spiral turn.
    body = []
    for ai, (color, n) in enumerate(zip(arm_cols, weights)):
        phase = ai * 2.1
        for i in range(n):
            t  = rnd.random()
            th = phase + t*3.1 + rnd.gauss(0, .13)
            rad = 16 + t*205
            sx = math.cos(th)*rad*1.08 + rnd.gauss(0, 9)
            sy = math.sin(th)*rad*1.00 + rnd.gauss(0, 10)
            rr = rnd.choice([1.1,1.4,1.7,2.0,2.6])
            op = rnd.uniform(.35,.95)
            cls = ' class="t%d"' % rnd.randrange(6) if rnd.random() < .38 else ""
            body.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%.2f"%s/>'
                        % (sx,sy,rr,color,op,cls))
    p.append('<g clip-path="url(#field)">')
    p.append('<g transform="translate(%d,%d) scale(1,0.78)">' % (CX,CY))
    p.append('<g>')
    p.append('<animateTransform attributeName="transform" type="rotate" '
             'from="0 0 0" to="360 0 0" dur="240s" repeatCount="indefinite"/>')
    p.extend(body)
    p.append('</g></g>')

    # static background dust, so the whole sky does not turn as one
    for i in range(70):
        sx = rnd.uniform(20, W-20); sy = rnd.uniform(16, H-16)
        cls = ' class="t%d"' % rnd.randrange(6) if rnd.random() < .3 else ""
        p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#8ea2d8" fill-opacity="%.2f"%s/>'
                 % (sx, sy, rnd.choice([0.8,1.0,1.3]), rnd.uniform(.12,.4), cls))
    p.append('</g>')

    p.append('<ellipse class="core" cx="%d" cy="%d" rx="62" ry="48" fill="url(#core)"/>' % (CX,CY))
    p.append('<circle class="core" cx="%d" cy="%d" r="4.5" fill="#ffffff" filter="url(#glow)"/>' % (CX,CY))

    p.append(text(44, 62, "REPO GALAXY", 10.5, BLUE, "700", MONO, ls=3.2))
    p.append(text(44, 98, D.get("handle","").lstrip("@").join(["@",""]), 29, "#86a5ff", "800"))
    p.append(text(44, 124, "%d stars \u00b7 %d repositories" % (D.get("star_count",0), D.get("repo_count",0)),
                  13.5, "#7f98d8", "600"))
    p.append(text(44, 146, "Each star is a repository, sized by its stars.", 11.5, MUTED))

    slots = [(548,150,"left"), (452,232,"left"), (556,292,"left"),
             (676,120,"right"), (690,196,"right"), (706,268,"right"), (838,154,"right")]
    maxstar = max([r.get("stars",0) for r in REPOS] or [1]) or 1
    for (nx,ny,side), repo in zip(slots, REPOS[:7]):
        st  = repo.get("stars",0)
        nr  = 4.2 + 4.3*math.sqrt(st/float(maxstar))
        col = repo.get("color") or "#9fd0ff"
        p.append('<circle class="halo" cx="%g" cy="%g" r="%g" fill="%s" fill-opacity="0.16"/>' % (nx,ny,nr*2.8,col))
        p.append('<circle cx="%g" cy="%g" r="%g" fill="%s" filter="url(#glow)"/>' % (nx,ny,nr,col))
        label = clip(repo.get("name",""), 21)
        slab  = "%s %d" % (STAR, st)
        if side == "right":
            p.append(text(nx+18, ny+4, label, 11.5, "#e8eeff", "600", UI, "start"))
            p.append(text(nx+18+len(label)*6.3+9, ny+4, slab, 11, "#9fb0e0", "600", UI, "start"))
        else:
            sx = nx-17
            p.append(text(sx, ny+4, slab, 11, "#9fb0e0", "600", UI, "end"))
            p.append(text(sx-(len(slab)*6.6+6), ny+4, label, 11.5, "#e8eeff", "600", UI, "end"))

    p.append(text(44, 274, "ARMS", 10, BLUE, "700", MONO, ls=3.2))
    ly = 300
    for lang in LANGS[:3]:
        p.append('<circle cx="50" cy="%g" r="4.5" fill="%s"/>' % (ly-4, lang.get("color","#888")))
        p.append(text(64, ly, clip(lang.get("name",""), 22), 12.5, "#dfe6fb", "700"))
        p.append(text(258, ly, "%d%%" % lang.get("pct",0), 12, "#8e9fd0", "600", UI, "end"))
        ly += 23
    p.append("</svg>")
    return "\n".join(p)

# --------------------------------------------------------------- projects ---
def donut(cx, cy, r, pct, arc, track="#1f3a63", sw=7):
    out = ['<circle cx="%g" cy="%g" r="%g" stroke="%s" stroke-width="%g" fill="none"/>' % (cx,cy,r,track,sw)]
    if pct >= 100:
        out.append('<circle cx="%g" cy="%g" r="%g" stroke="%s" stroke-width="%g" fill="none"/>' % (cx,cy,r,arc,sw))
    else:
        c = 2*math.pi*r
        out.append('<circle cx="%g" cy="%g" r="%g" stroke="%s" stroke-width="%g" fill="none" '
                   'stroke-linecap="round" stroke-dasharray="%.2f %.2f" transform="rotate(-90 %g %g)"/>'
                   % (cx,cy,r,arc,sw,c*pct/100.0,c,cx,cy))
    out.append(text(cx, cy+4.5, "%d%%" % pct, 12.5, WHITE, "700", UI, "middle"))
    return "".join(out)

def projects():
    W, CW, CH, GAP, PADX, TOP = 1000, 440, 180, 26, 38, 86
    cards = REPOS[:4]
    rows = max(1, (len(cards)+1)//2)
    H = TOP + CH*rows + GAP*(rows-1) + 34
    p = [head(W,H), DEFS]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,BG_OUT))
    p.append(panel(1,1,W-2,H-2,20))
    p.append(text(PADX, 46, "PROJECTS.LIST", 12.5, "#9fb3ff", "700", MONO, ls=1.6))
    p.append(text(PADX+150, 46, "./projects.sh --all", 12, "#5d6c9e", "500", MONO))
    p.append(text(W-PADX, 46, "%d projects" % len(cards), 12, "#6f7fb3", "500", MONO, "end"))

    for i, pr in enumerate(cards):
        x0 = PADX + (i % 2)*(CW+GAP)
        y0 = TOP + (i//2)*(CH+GAP)
        name = pr.get("name","")
        p.append(panel(x0, y0, CW, CH, 14, "#0a0e20", "#263166", 1.2))
        p.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#1d2650" stroke-width="1"/>' % (x0, y0+34, x0+CW, y0+34))
        p.append('<circle cx="%g" cy="%g" r="2.4" fill="#4d5c96"/>' % (x0+16, y0+20))
        p.append(text(x0+26, y0+24, clip(name, 38), 10.5, "#8795c6", "500", MONO))
        p.append('<circle cx="%g" cy="%g" r="3.6" fill="none" stroke="#3b4a86" stroke-width="1.4"/>' % (x0+CW-18, y0+20))
        short = clip(name, 23)
        p.append(text(x0+22, y0+62, short, 16.5, WHITE, "800", MONO))
        p.append('<rect x="%g" y="%g" width="8" height="2.4" fill="#8da4ff"/>' % (x0+22+len(short)*9.7+6, y0+60))
        for li, line in enumerate(wrap(pr.get("description",""), 40, 2)):
            p.append(text(x0+22, y0+86+li*16, line, 11, "#8d9cc4", "400", MONO))
        p.append(donut(x0+CW-62, y0+88, 25, int(pr.get("pct",0)), pr.get("color","#58a6ff")))
        tx, limit = x0+22, x0+CW-22
        for t in pr.get("topics", [])[:3]:
            tw = len(t)*6.0 + 18
            if tx + tw > limit: break
            p.append('<rect x="%g" y="%g" width="%g" height="20" rx="5" fill="#141b3a" stroke="#2a3568" stroke-width="1"/>' % (tx, y0+118, tw))
            p.append(text(tx+tw/2, y0+132, t, 9.5, "#8ca0e0", "500", MONO, "middle"))
            tx += tw + 7
        p.append(text(x0+22, y0+162, "%s %d" % (STAR, pr.get("stars",0)), 11, "#e3b341", "600", MONO))
        p.append(text(x0+58, y0+162, pr.get("updated",""), 11, "#64729f", "400", MONO))
    p.append("</svg>")
    return "\n".join(p)

# -------------------------------------------------------------- languages ---
def languages():
    W = 1000
    H = 108 + 31*len(LANGS) + 30
    p = [head(W,H), DEFS]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,BG_OUT))
    p.append(panel(1,1,W-2,H-2,20))
    p.append(panel(30,30,W-60,H-60,14,"#0a0e20","#222c5c",1.2))
    p.append(text(58, 74, "Language Stack", 24, WHITE, "800"))
    p.append(text(58, 96, "Repository-weighted technologies", 12, BLUE, "700"))
    p.append(text(W-96, 74, "> stack.scan", 13, "#7f9bff", "600", MONO, "end"))
    p.append('<rect x="%g" y="66" width="9" height="2.4" fill="#8da4ff"/>' % (W-86))
    BX, BW, y = 370, 500, 112
    for lang in LANGS:
        col, pct = lang.get("color","#888"), lang.get("pct",0)
        p.append('<circle cx="64" cy="%g" r="4.6" fill="%s"/>' % (y, col))
        p.append(text(80, y+4.5, clip(lang.get("name",""), 26), 13.5, "#e6ecff", "600"))
        p.append(text(BX-28, y+4.5, "%d%%" % pct, 13, col, "700", UI, "end"))
        p.append('<rect x="%g" y="%g" width="%g" height="11" rx="5.5" fill="%s"/>' % (BX, y-5.5, BW, TRACK))
        p.append('<rect x="%g" y="%g" width="%g" height="11" rx="5.5" fill="%s"/>' % (BX, y-5.5, max(26, BW*pct/100.0), col))
        y += 31
    p.append("</svg>")
    return "\n".join(p)

# ----------------------------------------------------------------- social ---
def connect():
    W, H = 1000, 128
    p = [head(W,H), DEFS]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,BG_OUT))
    p.append(panel(1,1,W-2,H-2,20))
    widths = [max(150, len(l.get("handle",""))*8.2 + 74) for l in LINKS]
    x = (W - (sum(widths) + 22*(len(widths)-1)))/2.0
    for link, pw in zip(LINKS, widths):
        label, handle = link.get("label",""), link.get("handle","")
        p.append(panel(x, 30, pw, 68, 16, "#0c1228", "#2e3a74", 1.2))
        p.append('<circle cx="%g" cy="64" r="15" fill="#161d3f" stroke="#39458a" stroke-width="1.2"/>' % (x+30))
        p.append(text(x+30, 69, label[:1], 14, "#b9c8ff", "800", UI, "middle"))
        p.append(text(x+54, 58, label.upper(), 9, "#6c7cb5", "700", MONO, ls=1.1))
        p.append(text(x+54, 76, handle, 14, "#e9eeff", "800"))
        x += pw + 22
    p.append("</svg>")
    return "\n".join(p)

# ------------------------------------------------------------------ write ---
for fn, svg in (("galaxy.svg", galaxy()), ("projects.svg", projects()),
                ("languages.svg", languages()), ("connect.svg", connect())):
    with io.open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", fn, len(svg))

readme = os.path.join(ROOT, "README.md")
if os.path.exists(readme):
    with io.open(readme, encoding="utf-8") as f:
        md = f.read()
    line = (u"  <b>%d</b> public repositories, <b>%d</b> stars, <b>%d</b> contributions in the "
            u"last year, a longest streak of <b>%d</b> days and <b>%d</b> followers."
            % (D.get("repo_count",0), D.get("star_count",0), D.get("contributions",0),
               D.get("longest_streak",0), D.get("followers",0)))
    a, b = u"<!--STATS:START-->", u"<!--STATS:END-->"
    if a in md and b in md:
        pre, rest = md.split(a, 1)
        _, post = rest.split(b, 1)
        md = pre + a + u"\n" + line + u"\n" + b + post
        with io.open(readme, "w", encoding="utf-8") as f:
            f.write(md)
        print("updated README stats line")
