# -*- coding: utf-8 -*-
import math, random, os, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

UI  = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO= "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace"

BG_OUT   = "#070b18"
BG_IN    = "#0b1022"
BORDER   = "#2b3a7a"
WHITE    = "#ffffff"
BLUE     = "#6f8dff"
BLUE_DIM = "#7f8fc4"
MUTED    = "#5b6a99"
ORANGE   = "#f97316"
LBLUE    = "#58a6ff"
YELLOW   = "#eab308"
RED      = "#e5484d"
TRACK    = "#2a3152"

def esc(s):
    return (s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;"))

def head(w,h,extra=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'fill="none" role="img">%s' % (w,h,w,h,extra))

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

def panel(x,y,w,h,r=18,fill="url(#card)",stroke="url(#edge)",sw=1.4):
    return ('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" stroke-width="%g"/>'
            % (x,y,w,h,r,fill,stroke,sw))

def text(x,y,s,size=13,fill=WHITE,weight="400",family=UI,anchor="start",ls=None,op=None):
    a = ' text-anchor="%s"' % anchor if anchor!="start" else ""
    l = ' letter-spacing="%g"' % ls if ls else ""
    o = ' opacity="%g"' % op if op else ""
    return ('<text x="%g" y="%g" font-family="%s" font-size="%g" font-weight="%s" fill="%s"%s%s%s>%s</text>'
            % (x,y,family,size,weight,fill,a,l,o,esc(s)))

# ----------------------------------------------------------------- galaxy ---
def galaxy():
    W,H = 1000, 400
    p = [head(W,H), DEFS]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,BG_OUT))
    p.append(panel(1,1,W-2,H-2,20))

    cx, cy = 648, 196
    rnd = random.Random(20802)
    stars = []
    # three logarithmic arms, weighted like the language mix
    arms = [(ORANGE, 150, 0.0), (LBLUE, 42, 2.1), (YELLOW, 34, 4.2)]
    for color, n, phase in arms:
        for i in range(n):
            t = rnd.random()
            th = phase + t*3.1 + rnd.gauss(0, .13)
            rad = 16 + t*205
            sx = cx + math.cos(th)*rad*1.08 + rnd.gauss(0, 9)
            sy = cy + math.sin(th)*rad*0.78 + rnd.gauss(0, 8)
            if 14 < sx < W-14 and 58 < sy < H-54:
                rr = rnd.choice([1.1,1.4,1.7,2.0,2.6])
                op = rnd.uniform(.35,.95)
                stars.append((sx,sy,rr,color,op))
    for i in range(70):  # dust
        sx = rnd.uniform(30, W-30); sy = rnd.uniform(62, H-58)
        stars.append((sx,sy,rnd.choice([0.8,1.0,1.3]),"#8ea2d8",rnd.uniform(.12,.4)))
    for sx,sy,rr,c,op in stars:
        p.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (sx,sy,rr,c,op))

    p.append('<ellipse cx="%d" cy="%d" rx="62" ry="48" fill="url(#core)"/>' % (cx,cy))
    p.append('<circle cx="%d" cy="%d" r="4.5" fill="#ffffff" filter="url(#glow)"/>' % (cx,cy))

    # headline block
    p.append(text(44, 62, "REPO GALAXY", 10.5, BLUE, "700", MONO, ls=3.2))
    p.append(text(44, 98, "@kopika0208", 29, "#86a5ff", "800"))
    p.append(text(44, 124, "6 stars \u00b7 16 repositories", 13.5, "#7f98d8", "600"))
    p.append(text(44, 146, "Each star is a repository, sized by its stars.", 11.5, MUTED))

    # labelled repos  (x, y, radius, label, stars, colour)
    nodes = [
        (548, 164, 5.5, "MeetMate-AI-Meeting-", 0, "#9fd0ff"),
        (466, 236, 5.0, "Agentic-AI-Projects", 1, "#9fd0ff"),
        (556, 254, 4.5, "AI-Coding-Assistant", 0, "#9fd0ff"),
        (668, 139, 5.0, "Multi-Class-Abnormal", 0, ORANGE),
        (683, 211, 9.5, "AskLegal.ai-AI-Legal", 5, "#8ab4ff"),
        (795, 199, 4.5, None, 0, "#9fd0ff"),
        (797, 265, 5.0, None, 0, ORANGE),
    ]
    for nx,ny,nr,label,st,col in nodes:
        p.append('<circle cx="%g" cy="%g" r="%g" fill="%s" opacity="0.18"/>' % (nx,ny,nr*2.6,col))
        p.append('<circle cx="%g" cy="%g" r="%g" fill="%s" filter="url(#glow)"/>' % (nx,ny,nr,col))
        if label is None:
            continue
        right = nx > cx
        starlab = "★ %d" % st
        sw = len(starlab)*6.6 + 6
        if right:
            tx = nx + 18
            p.append(text(tx, ny+4, label, 11.5, "#e8eeff", "600", UI, "start"))
            p.append(text(tx + len(label)*6.3 + 9, ny+4, starlab, 11, "#9fb0e0", "600", UI, "start"))
        else:
            sx = nx - 17
            p.append(text(sx, ny+4, starlab, 11, "#9fb0e0", "600", UI, "end"))
            p.append(text(sx - sw, ny+4, label, 11.5, "#e8eeff", "600", UI, "end"))

    # ARMS legend
    p.append(text(44, 274, "ARMS", 10, BLUE, "700", MONO, ls=3.2))
    legend = [("Jupyter Notebook","94%",ORANGE), ("Python","4%",LBLUE), ("JavaScript","1%",YELLOW)]
    ly = 300
    for name,pct,col in legend:
        p.append('<circle cx="50" cy="%g" r="4.5" fill="%s"/>' % (ly-4, col))
        p.append(text(64, ly, name, 12.5, "#dfe6fb", "700"))
        p.append(text(258, ly, pct, 12, "#8e9fd0", "600", UI, "end"))
        ly += 23
    p.append("</svg>")
    return "\n".join(p)

# --------------------------------------------------------------- projects ---
PROJECTS = [
  dict(slug="Multi-Class-Abnormality-Detection-in-Vi\u2026", name="Multi-Class-Abnormality\u2026",
       d1="Video capsule endoscopy (VCE) is an", d2="important innovation for gastroentero\u2026",
       pct=100, arc=ORANGE, track="#2b2340",
       tags=["convolutional-neural-network","ensemble-model","gastroenterology"],
       stars=0, upd="updated 1y ago"),
  dict(slug="AskLegal.ai-AI-Legal-Assistant", name="AskLegal.ai-AI-Legal-As\u2026",
       d1="An AI-powered legal assistant designed", d2="to assist with legal queries using a\u2026",
       pct=55, arc=RED, track="#1f3a63",
       tags=["flask","gemini-api","inlegalbert"],
       stars=5, upd="updated 1y ago"),
  dict(slug="Agentic-AI-Projects", name="Agentic-AI-Projects",
       d1="This repository contains a collection", d2="of hands-on mini agentic AI projects\u2026",
       pct=60, arc=ORANGE, track="#1f3a63",
       tags=["agentic-ai","gemini-api","groq-api"],
       stars=1, upd="updated 1y ago"),
  dict(slug="AI-Coding-Assistant", name="AI-Coding-Assistant",
       d1="An intelligent assistant that makes", d2="programming easier by providing real-\u2026",
       pct=100, arc=LBLUE, track="#1f3a63",
       tags=["chatbot","generative-ai","langchain"],
       stars=0, upd="updated 1y ago"),
]

def donut(cx, cy, r, pct, arc, track, sw=7):
    out = []
    out.append('<circle cx="%g" cy="%g" r="%g" stroke="%s" stroke-width="%g" fill="none"/>' % (cx,cy,r,track,sw))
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
    W = 1000
    CW, CH, GAP = 440, 180, 26
    PADX, TOP = 38, 86
    H = TOP + CH*2 + GAP + 34
    p = [head(W,H), DEFS]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,BG_OUT))
    p.append(panel(1,1,W-2,H-2,20))

    p.append(text(PADX, 46, "PROJECTS.LIST", 12.5, "#9fb3ff", "700", MONO, ls=1.6))
    p.append(text(PADX+150, 46, "./projects.sh --all", 12, "#5d6c9e", "500", MONO))
    p.append(text(W-PADX, 46, "4 projects", 12, "#6f7fb3", "500", MONO, "end"))

    for i, pr in enumerate(PROJECTS):
        cx0 = PADX + (i % 2)*(CW+GAP)
        cy0 = TOP + (i//2)*(CH+GAP)
        p.append(panel(cx0, cy0, CW, CH, 14, "#0a0e20", "#263166", 1.2))
        # title bar
        p.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#1d2650" stroke-width="1"/>'
                 % (cx0, cy0+34, cx0+CW, cy0+34))
        p.append('<circle cx="%g" cy="%g" r="2.4" fill="#4d5c96"/>' % (cx0+16, cy0+20))
        p.append(text(cx0+26, cy0+24, pr["slug"][:38], 10.5, "#8795c6", "500", MONO))
        p.append('<circle cx="%g" cy="%g" r="3.6" fill="none" stroke="#3b4a86" stroke-width="1.4"/>'
                 % (cx0+CW-18, cy0+20))
        # name + cursor
        p.append(text(cx0+22, cy0+62, pr["name"], 16.5, WHITE, "800", MONO))
        p.append('<rect x="%g" y="%g" width="8" height="2.4" fill="#8da4ff"/>'
                 % (cx0+22+len(pr["name"])*9.7+6, cy0+60))
        # description
        p.append(text(cx0+22, cy0+86, pr["d1"], 11, "#8d9cc4", "400", MONO))
        p.append(text(cx0+22, cy0+102, pr["d2"], 11, "#8d9cc4", "400", MONO))
        # donut
        p.append(donut(cx0+CW-62, cy0+88, 25, pr["pct"], pr["arc"], pr["track"]))
        # tags
        tx = cx0+22
        for t in pr["tags"]:
            tw = len(t)*6.0 + 18
            p.append('<rect x="%g" y="%g" width="%g" height="20" rx="5" fill="#141b3a" stroke="#2a3568" stroke-width="1"/>'
                     % (tx, cy0+118, tw))
            p.append(text(tx+tw/2, cy0+132, t, 9.5, "#8ca0e0", "500", MONO, "middle"))
            tx += tw + 7
        # footer
        p.append(text(cx0+22, cy0+162, "\u2605 %d" % pr["stars"], 11, "#e3b341", "600", MONO))
        p.append(text(cx0+58, cy0+162, pr["upd"], 11, "#64729f", "400", MONO))
    p.append("</svg>")
    return "\n".join(p)

# -------------------------------------------------------------- languages ---
LANGS = [("Jupyter Notebook", 94, ORANGE), ("Python", 4, LBLUE),
         ("JavaScript", 1, YELLOW), ("TypeScript", 0, "#3178c6"), ("HTML", 0, "#e34c26")]

def languages():
    W,H = 1000, 300
    p = [head(W,H), DEFS]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,BG_OUT))
    p.append(panel(1,1,W-2,H-2,20))
    p.append(panel(30,30,W-60,H-60,14,"#0a0e20","#222c5c",1.2))

    p.append(text(58, 74, "Language Stack", 24, WHITE, "800"))
    p.append(text(58, 96, "Repository-weighted technologies", 12, "#6f8dff", "700"))
    p.append(text(W-96, 74, "> stack.scan", 13, "#7f9bff", "600", MONO, "end"))
    p.append('<rect x="%g" y="66" width="9" height="2.4" fill="#8da4ff"/>' % (W-86))

    BX, BW = 370, 500
    y = 112
    for name,pct,col in LANGS:
        p.append('<circle cx="64" cy="%g" r="4.6" fill="%s"/>' % (y, col))
        p.append(text(80, y+4.5, name, 13.5, "#e6ecff", "600"))
        p.append(text(BX-28, y+4.5, "%d%%" % pct, 13, col, "700", UI, "end"))
        p.append('<rect x="%g" y="%g" width="%g" height="11" rx="5.5" fill="%s"/>' % (BX, y-5.5, BW, TRACK))
        fw = max(26, BW*pct/100.0)
        p.append('<rect x="%g" y="%g" width="%g" height="11" rx="5.5" fill="%s"/>' % (BX, y-5.5, fw, col))
        y += 31
    p.append("</svg>")
    return "\n".join(p)

# ----------------------------------------------------------------- social ---
LINKS = [("GitHub", "@Kopika0208"), ("LinkedIn", "kopika-m"), ("Email", "kopika0208@gmail.com")]

def connect():
    W,H = 1000, 128
    p = [head(W,H), DEFS]
    p.append('<rect width="%d" height="%d" rx="20" fill="%s"/>' % (W,H,BG_OUT))
    p.append(panel(1,1,W-2,H-2,20))
    pills = []
    for label, handle in LINKS:
        pills.append(max(150, len(handle)*8.2 + 74))
    total = sum(pills) + 22*(len(pills)-1)
    x = (W-total)/2.0
    for (label, handle), pw in zip(LINKS, pills):
        p.append(panel(x, 30, pw, 68, 16, "#0c1228", "#2e3a74", 1.2))
        p.append('<circle cx="%g" cy="64" r="15" fill="#161d3f" stroke="#39458a" stroke-width="1.2"/>' % (x+30))
        p.append(text(x+30, 69, label[0], 14, "#b9c8ff", "800", UI, "middle"))
        p.append(text(x+54, 58, label.upper(), 9, "#6c7cb5", "700", MONO, ls=1.1))
        p.append(text(x+54, 76, handle, 14, "#e9eeff", "800"))
        x += pw + 22
    p.append("</svg>")
    return "\n".join(p)

for fn, data in (("galaxy.svg", galaxy()), ("projects.svg", projects()),
                 ("languages.svg", languages()), ("connect.svg", connect())):
    with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
        f.write(data)
    print("wrote", fn, len(data))
