# -*- coding: utf-8 -*-
"""Render the profile README panels as static SVG, in dark and light themes.

Usage:  python assets/generate.py [out_dir]

Reads <out_dir>/data.json (written by scripts/fetch_stats.py) and writes
galaxy.svg / galaxy-light.svg and the same pair for projects, languages and
connect. Also refreshes the stats line in README.md between the STATS markers.
"""
import math, random, os, sys, json, io

OUT  = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.abspath(OUT))
os.makedirs(OUT, exist_ok=True)

with io.open(os.path.join(OUT, "data.json"), encoding="utf-8") as f:
    D = json.load(f)

UI   = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace"
ELL  = u"\u2026"
STAR = u"\u2605"

# --------------------------------------------------------------- palettes ---
DARK = dict(
    bg="#070b18",
    card=["#0c1026", "#090d1c", "#120d22"],
    edge=[("#3b4bb0", .95), ("#2a3570", .55), ("#6b4bb0", .85)],
    core=[("#ffffff", .95), ("#a9c0ff", .45), ("#4d6bd8", 0)],
    core_dot="#ffffff", glow_blur=3,
    text="#ffffff", handle="#86a5ff", sub="#7f98d8", muted="#5b6a99", accent="#6f8dff",
    subcard="#0a0e20", subborder="#263166", divider="#1d2650",
    slug="#8795c6", dot="#4d5c96", ring="#3b4a86", desc="#8d9cc4",
    chip_bg="#141b3a", chip_border="#2a3568", chip_text="#8ca0e0",
    star="#e3b341", upd="#64729f", track="#2a3152", donut_track="#1f3a63",
    lang_name="#e6ecff", legend_name="#dfe6fb", legend_pct="#8e9fd0",
    node_label="#e8eeff", node_star="#9fb0e0",
    dust="#8ea2d8", dust_op=(.12, .40), star_op=(.35, .95), halo_op=.16,
    proj_head="#9fb3ff", proj_cmd="#5d6c9e", proj_count="#6f7fb3", cursor="#8da4ff",
    lang_card="#0a0e20", lang_border="#222c5c", scan="#7f9bff", pct_text=None,
    pill_bg="#0c1228", pill_border="#2e3a74", pill_circle="#161d3f", pill_ring="#39458a",
    pill_initial="#b9c8ff", pill_label="#6c7cb5", pill_handle="#e9eeff",
    on_light=False,
)

LIGHT = dict(
    # GitHub Primer light: the panels should sit on the page, not on tinted cards.
    bg="#ffffff",
    card=["#ffffff", "#ffffff", "#ffffff"],
    edge=[("#d1d9e0", 1), ("#d1d9e0", 1), ("#d1d9e0", 1)],
    core=[("#0969da", .30), ("#54aeff", .14), ("#ffffff", 0)],
    core_dot="#0969da", glow_blur=2.2,
    text="#1f2328", handle="#0969da", sub="#59636e", muted="#6e7781", accent="#0969da",
    subcard="#ffffff", subborder="#d1d9e0", divider="#d8dee4",
    slug="#59636e", dot="#8c959f", ring="#afb8c1", desc="#59636e",
    chip_bg="#ddf4ff", chip_border="#b6e3ff", chip_text="#0969da",
    star="#9a6700", upd="#6e7781", track="#eaeef2", donut_track="#eaeef2",
    lang_name="#1f2328", legend_name="#1f2328", legend_pct="#59636e",
    node_label="#1f2328", node_star="#59636e",
    dust="#8c959f", dust_op=(.18, .45), star_op=(.50, 1.0), halo_op=.12,
    proj_head="#0969da", proj_cmd="#6e7781", proj_count="#6e7781", cursor="#0969da",
    lang_card="#f6f8fa", lang_border="#d1d9e0", scan="#0969da",
    pill_bg="#f6f8fa", pill_border="#d1d9e0", pill_circle="#ffffff", pill_ring="#d1d9e0",
    pill_initial="#0969da", pill_label="#6e7781", pill_handle="#1f2328",
    pct_text="#59636e",
    on_light=True,
)

def _rgb(h):
    h = (h or "#888888").lstrip("#")
    if len(h) == 3:
        h = "".join(c*2 for c in h)
    try:
        return int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    except ValueError:
        return 136,136,136

def _lum(h):
    r,g,b = _rgb(h)
    return (0.2126*r + 0.7152*g + 0.0722*b)/255.0

def ink(h, T):
    """Language colours come from GitHub and some (JS yellow) vanish on white.
    Darken them until they carry enough contrast against a light panel."""
    if not T["on_light"]:
        return h
    r,g,b = _rgb(h)
    guard = 0
    while _lum("#%02x%02x%02x" % (r,g,b)) > 0.52 and guard < 8:
        r,g,b = int(r*0.78), int(g*0.78), int(b*0.78)
        guard += 1
    return "#%02x%02x%02x" % (r,g,b)

# ----------------------------------------------------------------- helpers ---
def esc(s):
    return (u"%s" % s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def head(w,h):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'fill="none" role="img">' % (w,h,w,h))

def defs(T):
    c0,c1,c2 = T["card"]
    (e0,o0),(e1,o1),(e2,o2) = T["edge"]
    (g0,p0),(g1,p1),(g2,p2) = T["core"]
    return ("""
<defs>
  <linearGradient id="card" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%%" stop-color="%s"/><stop offset="55%%" stop-color="%s"/><stop offset="100%%" stop-color="%s"/>
  </linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%%" stop-color="%s" stop-opacity="%s"/>
    <stop offset="45%%" stop-color="%s" stop-opacity="%s"/>
    <stop offset="100%%" stop-color="%s" stop-opacity="%s"/>
  </linearGradient>
  <radialGradient id="core" cx="50%%" cy="50%%" r="50%%">
    <stop offset="0%%" stop-color="%s" stop-opacity="%s"/>
    <stop offset="35%%" stop-color="%s" stop-opacity="%s"/>
    <stop offset="100%%" stop-color="%s" stop-opacity="%s"/>
  </radialGradient>
  <filter id="glow" x="-80%%" y="-80%%" width="260%%" height="260%%">
    <feGaussianBlur stdDeviation="%s" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
""" % (c0,c1,c2, e0,o0,e1,o1,e2,o2, g0,p0,g1,p1,g2,p2, T["glow_blur"]))

# Motion is CSS + SMIL only, so it survives being embedded as <img> in a
# README, where scripts never run. Reduced-motion users get stillness.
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

def text(x,y,s,size=13,fill="#000",weight="400",family=UI,anchor="start",ls=None,op=None):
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

LANGS = D.get("languages", [])[:5]
REPOS = D.get("repos", [])
LINKS = D.get("links", [])

def featured():
    """Repos for the Brightest stars cards.

    data.json -> "featured": ["Repo-Name", ...] picks them by name, in that
    order, up to six. Leave it empty and the top four by stars are used.
    Names are matched case-insensitively; an unknown one is reported and
    skipped rather than breaking the render.
    """
    wanted = D.get("featured") or []
    by_name = {}
    for r in REPOS:
        by_name[(r.get("name") or "").lower()] = r
    picked, missing = [], []
    for n in wanted:
        r = by_name.get((u"%s" % n).strip().lower())
        if r is not None and r not in picked:
            picked.append(r)
        else:
            missing.append(n)
    if missing:
        print("featured: not found in data.json -> %s" % ", ".join(missing))
    return picked[:6] or REPOS[:4]

CARDS = featured()

# ----------------------------------------------------------------- galaxy ---
def galaxy(T):
    W, H = 1000, 400
    CX, CY = 648, 196
    p = [head(W,H), defs(T), STYLE]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,T["bg"]))
    p.append(panel(1,1,W-2,H-2,20))
    p.append('<clipPath id="field"><rect x="2" y="2" width="%d" height="%d" rx="19"/></clipPath>' % (W-4,H-4))

    rnd = random.Random(20802)
    cols = [ink(l.get("color") or "#f97316", T) for l in LANGS[:3]] or [ink("#f97316", T)]
    while len(cols) < 3:
        cols.append(ink("#58a6ff", T))

    lo, hi = T["star_op"]
    body = []
    for ai, (color, n) in enumerate(zip(cols, [150, 42, 34])):
        for i in range(n):
            t  = rnd.random()
            th = ai*2.1 + t*3.1 + rnd.gauss(0, .13)
            rad = 16 + t*205
            sx = math.cos(th)*rad*1.08 + rnd.gauss(0, 9)
            sy = math.sin(th)*rad*1.00 + rnd.gauss(0, 10)
            cls = ' class="t%d"' % rnd.randrange(6) if rnd.random() < .38 else ""
            body.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%.2f"%s/>'
                        % (sx, sy, rnd.choice([1.1,1.4,1.7,2.0,2.6]), color, rnd.uniform(lo,hi), cls))

    p.append('<g clip-path="url(#field)">')
    p.append('<g transform="translate(%d,%d) scale(1,0.78)"><g>' % (CX,CY))
    p.append('<animateTransform attributeName="transform" type="rotate" '
             'from="0 0 0" to="360 0 0" dur="240s" repeatCount="indefinite"/>')
    p.extend(body)
    p.append('</g></g>')
    dlo, dhi = T["dust_op"]
    for i in range(70):
        cls = ' class="t%d"' % rnd.randrange(6) if rnd.random() < .3 else ""
        p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%.2f"%s/>'
                 % (rnd.uniform(20,W-20), rnd.uniform(16,H-16), rnd.choice([0.8,1.0,1.3]),
                    T["dust"], rnd.uniform(dlo,dhi), cls))
    p.append('</g>')

    p.append('<ellipse class="core" cx="%d" cy="%d" rx="62" ry="48" fill="url(#core)"/>' % (CX,CY))
    p.append('<circle class="core" cx="%d" cy="%d" r="4.5" fill="%s" filter="url(#glow)"/>' % (CX,CY,T["core_dot"]))

    p.append(text(44, 62, "REPO GALAXY", 10.5, T["accent"], "700", MONO, ls=3.2))
    p.append(text(44, 98, "@" + D.get("handle","").lstrip("@"), 29, T["handle"], "800"))
    p.append(text(44, 124, "%d stars \u00b7 %d repositories" % (D.get("star_count",0), D.get("repo_count",0)),
                  13.5, T["sub"], "600"))
    p.append(text(44, 146, "Each star is a repository, sized by its stars.", 11.5, T["muted"]))

    slots = [(548,150,"left"), (452,232,"left"), (556,292,"left"),
             (676,120,"right"), (690,196,"right"), (706,268,"right"), (838,154,"right")]
    maxstar = max([r.get("stars",0) for r in REPOS] or [1]) or 1
    for (nx,ny,side), repo in zip(slots, REPOS[:7]):
        st  = repo.get("stars",0)
        nr  = 4.2 + 4.3*math.sqrt(st/float(maxstar))
        col = ink(repo.get("color") or "#58a6ff", T)
        p.append('<circle class="halo" cx="%g" cy="%g" r="%g" fill="%s" fill-opacity="%g"/>'
                 % (nx, ny, nr*2.8, col, T["halo_op"]))
        p.append('<circle cx="%g" cy="%g" r="%g" fill="%s" filter="url(#glow)"/>' % (nx,ny,nr,col))
        label = clip(repo.get("name",""), 21)
        slab  = "%s %d" % (STAR, st)
        if side == "right":
            p.append(text(nx+18, ny+4, label, 11.5, T["node_label"], "600", UI, "start"))
            p.append(text(nx+18+len(label)*6.3+9, ny+4, slab, 11, T["node_star"], "600", UI, "start"))
        else:
            sx = nx-17
            p.append(text(sx, ny+4, slab, 11, T["node_star"], "600", UI, "end"))
            p.append(text(sx-(len(slab)*6.6+6), ny+4, label, 11.5, T["node_label"], "600", UI, "end"))

    p.append(text(44, 274, "ARMS", 10, T["accent"], "700", MONO, ls=3.2))
    ly = 300
    for lang in LANGS[:3]:
        p.append('<circle cx="50" cy="%g" r="4.5" fill="%s"/>' % (ly-4, lang.get("color","#888")))
        p.append(text(64, ly, clip(lang.get("name",""), 22), 12.5, T["legend_name"], "700"))
        p.append(text(258, ly, "%d%%" % lang.get("pct",0), 12, T["legend_pct"], "600", UI, "end"))
        ly += 23
    p.append("</svg>")
    return "\n".join(p)

# --------------------------------------------------------------- projects ---
def donut(T, cx, cy, r, pct, arc, sw=7):
    out = ['<circle cx="%g" cy="%g" r="%g" stroke="%s" stroke-width="%g" fill="none"/>'
           % (cx,cy,r,T["donut_track"],sw)]
    if pct >= 100:
        out.append('<circle cx="%g" cy="%g" r="%g" stroke="%s" stroke-width="%g" fill="none"/>' % (cx,cy,r,arc,sw))
    else:
        c = 2*math.pi*r
        out.append('<circle cx="%g" cy="%g" r="%g" stroke="%s" stroke-width="%g" fill="none" '
                   'stroke-linecap="round" stroke-dasharray="%.2f %.2f" transform="rotate(-90 %g %g)"/>'
                   % (cx,cy,r,arc,sw,c*pct/100.0,c,cx,cy))
    out.append(text(cx, cy+4.5, "%d%%" % pct, 12.5, T["text"], "700", UI, "middle"))
    return "".join(out)

def projects(T):
    W, CW, CH, GAP, PADX, TOP = 1000, 440, 180, 26, 38, 86
    cards = CARDS
    rows = max(1, (len(cards)+1)//2)
    H = TOP + CH*rows + GAP*(rows-1) + 34
    p = [head(W,H), defs(T)]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,T["bg"]))
    p.append(panel(1,1,W-2,H-2,20))
    p.append(text(PADX, 46, "PROJECTS.LIST", 12.5, T["proj_head"], "700", MONO, ls=1.6))
    p.append(text(PADX+150, 46, "./projects.sh --all", 12, T["proj_cmd"], "500", MONO))
    p.append(text(W-PADX, 46, "%d projects" % len(cards), 12, T["proj_count"], "500", MONO, "end"))

    for i, pr in enumerate(cards):
        x0 = PADX + (i % 2)*(CW+GAP)
        y0 = TOP + (i//2)*(CH+GAP)
        name = pr.get("name","")
        p.append(panel(x0, y0, CW, CH, 14, T["subcard"], T["subborder"], 1.2))
        p.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="1"/>'
                 % (x0, y0+34, x0+CW, y0+34, T["divider"]))
        p.append('<circle cx="%g" cy="%g" r="2.4" fill="%s"/>' % (x0+16, y0+20, T["dot"]))
        p.append(text(x0+26, y0+24, clip(name, 38), 10.5, T["slug"], "500", MONO))
        p.append('<circle cx="%g" cy="%g" r="3.6" fill="none" stroke="%s" stroke-width="1.4"/>'
                 % (x0+CW-18, y0+20, T["ring"]))
        short = clip(name, 23)
        p.append(text(x0+22, y0+62, short, 16.5, T["text"], "800", MONO))
        p.append('<rect x="%g" y="%g" width="8" height="2.4" fill="%s"/>'
                 % (x0+22+len(short)*9.7+6, y0+60, T["cursor"]))
        for li, line in enumerate(wrap(pr.get("description",""), 40, 2)):
            p.append(text(x0+22, y0+86+li*16, line, 11, T["desc"], "400", MONO))
        p.append(donut(T, x0+CW-62, y0+88, 25, int(pr.get("pct",0)), ink(pr.get("color","#58a6ff"), T)))
        # A repo with no topics set on GitHub would leave a blank band here,
        # so fall back to its primary language rather than render an empty card.
        chips = pr.get("topics", [])[:3]
        if not chips and pr.get("language"):
            chips = [pr["language"]]
        tx, limit = x0+22, x0+CW-22
        for t in chips:
            tw = len(t)*6.0 + 18
            if tx + tw > limit: break
            p.append('<rect x="%g" y="%g" width="%g" height="20" rx="5" fill="%s" stroke="%s" stroke-width="1"/>'
                     % (tx, y0+118, tw, T["chip_bg"], T["chip_border"]))
            p.append(text(tx+tw/2, y0+132, t, 9.5, T["chip_text"], "500", MONO, "middle"))
            tx += tw + 7
        p.append(text(x0+22, y0+162, "%s %d" % (STAR, pr.get("stars",0)), 11, T["star"], "600", MONO))
        p.append(text(x0+58, y0+162, pr.get("updated",""), 11, T["upd"], "400", MONO))
    p.append("</svg>")
    return "\n".join(p)

# -------------------------------------------------------------- languages ---
def languages(T):
    W = 1000
    H = 108 + 31*len(LANGS) + 30
    p = [head(W,H), defs(T)]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,T["bg"]))
    p.append(panel(1,1,W-2,H-2,20))
    p.append(panel(30,30,W-60,H-60,14,T["lang_card"],T["lang_border"],1.2))
    p.append(text(58, 74, "Language Stack", 24, T["text"], "800"))
    p.append(text(58, 96, "Repository-weighted technologies", 12, T["accent"], "700"))
    p.append(text(W-96, 74, "> stack.scan", 13, T["scan"], "600", MONO, "end"))
    p.append('<rect x="%g" y="66" width="9" height="2.4" fill="%s"/>' % (W-86, T["cursor"]))
    BX, BW, y = 370, 500, 112
    for lang in LANGS:
        # GitHub shows language colours untouched on white, so these stay raw;
        # the percentage goes neutral on light, where a pale hue would vanish.
        col, pct = lang.get("color","#888"), lang.get("pct",0)
        p.append('<circle cx="64" cy="%g" r="4.6" fill="%s"/>' % (y, col))
        p.append(text(80, y+4.5, clip(lang.get("name",""), 26), 13.5, T["lang_name"], "600"))
        p.append(text(BX-28, y+4.5, "%d%%" % pct, 13, T["pct_text"] or col, "700", UI, "end"))
        p.append('<rect x="%g" y="%g" width="%g" height="11" rx="5.5" fill="%s"/>' % (BX, y-5.5, BW, T["track"]))
        p.append('<rect x="%g" y="%g" width="%g" height="11" rx="5.5" fill="%s"/>'
                 % (BX, y-5.5, max(26, BW*pct/100.0), col))
        y += 31
    p.append("</svg>")
    return "\n".join(p)

# ----------------------------------------------------------------- social ---
def connect(T):
    W, H = 1000, 128
    p = [head(W,H), defs(T)]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,T["bg"]))
    p.append(panel(1,1,W-2,H-2,20))
    widths = [max(150, len(l.get("handle",""))*8.2 + 74) for l in LINKS]
    x = (W - (sum(widths) + 22*(len(widths)-1)))/2.0
    for link, pw in zip(LINKS, widths):
        label, handle = link.get("label",""), link.get("handle","")
        p.append(panel(x, 30, pw, 68, 16, T["pill_bg"], T["pill_border"], 1.2))
        p.append('<circle cx="%g" cy="64" r="15" fill="%s" stroke="%s" stroke-width="1.2"/>'
                 % (x+30, T["pill_circle"], T["pill_ring"]))
        p.append(text(x+30, 69, label[:1], 14, T["pill_initial"], "800", UI, "middle"))
        p.append(text(x+54, 58, label.upper(), 9, T["pill_label"], "700", MONO, ls=1.1))
        p.append(text(x+54, 76, handle, 14, T["pill_handle"], "800"))
        x += pw + 22
    p.append("</svg>")
    return "\n".join(p)

# ------------------------------------------------------------------ write ---
for suffix, T in (("", DARK), ("-light", LIGHT)):
    for stem, fn in (("galaxy", galaxy), ("projects", projects),
                     ("languages", languages), ("connect", connect)):
        svg = fn(T)
        path = os.path.join(OUT, "%s%s.svg" % (stem, suffix))
        with io.open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        print("wrote %-20s %6d bytes" % (os.path.basename(path), len(svg)))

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
        with io.open(readme, "w", encoding="utf-8") as f:
            f.write(pre + a + u"\n" + line + u"\n" + b + post)
        print("updated README stats line")
