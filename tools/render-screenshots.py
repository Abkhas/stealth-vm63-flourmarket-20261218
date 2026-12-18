#!/usr/bin/env python3
"""Render the four judge screenshots for THE FLOUR MARKET.
Scene-first: a bright inhabited dawn market fills the frame; the
belief trail (white flour prints curving to a dashed ghost), the
drifting mist banks, per-warden turn chips, the WARY cooling plate
and the numbered priced NEXT MOVE are all painted on the scene.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 640
FD = "/usr/share/fonts/truetype/dejavu/"
def F(sz, bold=True):
    return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)

INK = (26, 32, 44); CREAM = (255, 248, 230); GOLD = (255, 190, 60)
RED = (220, 38, 38); TEAL = (13, 110, 110); CYAN = (0, 190, 220)

def rr(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def text(d, xy, s, font, fill=CREAM, anchor="la", stroke=0, sfill=INK):
    d.text(xy, s, font=font, fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=sfill)

def plaza(d, rng, warm=0):
    # dawn sky strip + bright cobbled square (the board)
    for y in range(0, 120):
        t = y / 120
        d.line([(0, y), (W, y)], fill=(int(255-40*t), int(196-30*t), int(150-10*t)))
    d.ellipse([880, 8, 980, 108], fill=(255, 224, 130))          # sun
    d.ellipse([892, 20, 968, 96], fill=(255, 240, 180))
    # rooftops silhouette behind stalls
    for x, w, h, c in [(0,180,86,(150,80,70)),(170,150,64,(170,95,75)),
                       (640,170,78,(155,85,72)),(800,224,92,(145,78,68))]:
        d.rectangle([x, 120-h, x+w, 120], fill=c)
        d.polygon([(x-6,120-h),(x+w//2,120-h-34),(x+w+6,120-h)], fill=(120,55,50))
        for wx in range(x+18, x+w-20, 42):
            d.rectangle([wx, 120-h+18, wx+20, 120-h+44], fill=(255,214,120))
    # cobbles: bright warm floor, strong contrast for white prints/cones
    d.rectangle([0, 108, W, 566], fill=(232, 196, 150))
    for row in range(9):
        y = 118 + row * 52
        off = 34 if row % 2 else 0
        for col in range(-1, 16):
            x = col * 72 + off
            shade = rng.choice([(238,204,158),(226,188,140),(242,212,168),(220,180,132)])
            rr(d, [x+3, y+3, x+69, y+49], 12, shade, (196,158,112), 2)
    # central rug runner
    d.polygon([(330,566),(470,300),(600,300),(760,566)], fill=(168,52,58))
    d.polygon([(365,566),(495,320),(580,320),(705,566)], fill=(190,66,66))
    for i in range(6):
        y = 350 + i*38; wdt = 30 + i*14
        d.polygon([(537-wdt,y),(537,y+16),(537+wdt,y),(537,y-16)], outline=GOLD, width=3)

def stall(d, x, y, w, awn, label, goods):
    d.rectangle([x, y+58, x+w, y+150], fill=(122, 82, 52))       # counter
    d.rectangle([x, y+58, x+w, y+74], fill=(150, 104, 64))
    for i in range(6):                                            # striped awning
        c = awn if i % 2 == 0 else CREAM
        d.polygon([(x-8+i*(w+16)//6, y+58),(x-8+(i+1)*(w+16)//6, y+58),
                   (x+6+(i+1)*(w-12)//6, y),(x+6+i*(w-12)//6, y)], fill=c)
    d.line([(x-8, y+58), (x+w+8, y+58)], fill=INK, width=4)
    for px in (x+6, x+w-12):
        d.rectangle([px, y+58, px+7, y+150], fill=(90, 60, 38))
    rng = random.Random(x + y)
    for i in range(14):                                           # goods piles
        gx, gy = x+14+rng.randrange(w-34), y+80+rng.randrange(52)
        c = goods[i % len(goods)]
        d.ellipse([gx, gy, gx+24, gy+20], fill=c, outline=(0,0,0), width=1)
    rr(d, [x+w//2-52, y+14, x+w//2+52, y+42], 6, CREAM, INK, 2)
    text(d, (x+w//2, y+28), label, F(19), INK, "mm")

def sack(d, x, y, s=1.0, label=None):
    w, h = int(64*s), int(76*s)
    d.ellipse([x, y, x+w, y+h], fill=(238, 226, 196), outline=(150,120,80), width=3)
    d.polygon([(x+w//2-12, y+6),(x+w//2+12, y+6),(x+w//2, y-16*s)], fill=(214,196,158), outline=(150,120,80))
    d.arc([x+8, y+16, x+w-8, y+h-10], 20, 160, fill=(190,164,118), width=3)
    if label:
        text(d, (x+w//2, y+h//2), label, F(int(17*s)), (120,90,50), "ma")

def barrel(d, x, y):
    d.rounded_rectangle([x, y, x+52, y+74], 14, fill=(140, 92, 54), outline=(92,58,32), width=3)
    for yy in (y+14, y+58):
        d.line([(x+2, yy), (x+50, yy)], fill=(70,70,80), width=5)

def person(d, x, y, h, coat, scarf, hat, skin=(244,196,150), face=1,
           sack_=False, broad=1.0, hunch=0, lantern=False):
    """Cover-scale character: feet at (x,y), height h."""
    wdt = h * 0.42 * broad
    lean = hunch * h * 0.16
    d.ellipse([x-wdt*0.62, y-10, x+wdt*0.62, y+8], fill=(0,0,0,90))
    # cloak / coat trapezoid
    d.polygon([(x-wdt/2, y), (x-wdt*0.30+lean, y-h*0.72),
               (x+wdt*0.30+lean, y-h*0.72), (x+wdt/2, y)], fill=coat, outline=INK)
    d.line([(x+lean, y-h*0.70), (x, y-4)], fill=INK, width=3)
    # belt + satchel
    d.rectangle([x-wdt*0.36, y-h*0.40, x+wdt*0.36, y-h*0.34], fill=(70,45,28))
    d.rectangle([x+wdt*0.18, y-h*0.40, x+wdt*0.44, y-h*0.16], fill=(150,104,58), outline=INK, width=2)
    # arms
    d.line([(x-wdt*0.28+lean, y-h*0.66), (x-wdt*0.58, y-h*0.34)], fill=coat, width=int(h*0.11))
    d.line([(x+wdt*0.28+lean, y-h*0.66), (x+wdt*0.58, y-h*0.36)], fill=coat, width=int(h*0.11))
    d.ellipse([x-wdt*0.58-8, y-h*0.34-8, x-wdt*0.58+8, y-h*0.34+8], fill=skin, outline=INK, width=2)
    d.ellipse([x+wdt*0.58-8, y-h*0.36-8, x+wdt*0.58+8, y-h*0.36+8], fill=skin, outline=INK, width=2)
    if lantern:
        lx, ly = x+wdt*0.58, y-h*0.30
        d.line([(lx, ly-16), (lx, ly)], fill=INK, width=3)
        rr(d, [lx-13, ly, lx+13, ly+34], 5, (255,214,110), INK, 3)
        d.ellipse([lx-6, ly+8, lx+6, ly+26], fill=(255,150,40))
    if sack_:
        sack(d, x-wdt*0.95, y-h*0.62, 0.85, "FLOUR")
    # head + face
    hx, hy, hr = x+lean, y-h*0.84, h*0.145
    d.ellipse([hx-hr, hy-hr, hx+hr, hy+hr], fill=skin, outline=INK, width=3)
    for sgn in (-1, 1):
        ex = hx + sgn*hr*0.38 + face*hr*0.18
        d.ellipse([ex-3.4, hy-hr*0.22, ex+3.4, hy+hr*0.10], fill=INK)
        d.line([(ex-6, hy-hr*0.42), (ex+6, hy-hr*0.34)], fill=INK, width=3)
    d.arc([hx-hr*0.34+face*4, hy+hr*0.08, hx+hr*0.34+face*4, hy+hr*0.62],
          15, 165, fill=(140,70,50), width=3)
    d.ellipse([hx-hr*0.78, hy+hr*0.18, hx-hr*0.38, hy+hr*0.52], fill=(240,150,130))
    d.ellipse([hx+hr*0.38, hy+hr*0.18, hx+hr*0.78, hy+hr*0.52], fill=(240,150,130))
    # scarf + hat
    d.polygon([(hx-hr*0.95, hy+hr*0.78),(hx+hr*0.95, hy+hr*0.78),
               (hx+hr*0.55, hy+hr*1.55),(hx-hr*0.30, hy+hr*1.55)], fill=scarf, outline=INK)
    d.polygon([(hx+hr*0.45, hy+hr*1.2),(hx+hr*1.15, hy+hr*2.1),(hx+hr*0.62, hy+hr*2.2)],
              fill=scarf, outline=INK)
    if hat == "tall":
        d.rectangle([hx-hr*0.72, hy-hr*2.15, hx+hr*0.72, hy-hr*0.72], fill=(44,44,74), outline=INK, width=3)
        d.rectangle([hx-hr*1.25, hy-hr*0.92, hx+hr*1.25, hy-hr*0.66], fill=(44,44,74), outline=INK, width=3)
        d.rectangle([hx-hr*0.72, hy-hr*1.18, hx+hr*0.72, hy-hr*0.92], fill=GOLD)
    elif hat == "cap":
        d.pieslice([hx-hr*1.05, hy-hr*1.55, hx+hr*1.05, hy+hr*0.1], 180, 360, fill=(120,52,52), outline=INK, width=3)
        d.rectangle([hx, hy-hr*0.78, hx+hr*1.45*face, hy-hr*0.52], fill=(120,52,52), outline=INK, width=2)
    elif hat == "hood":
        d.arc([hx-hr*1.22, hy-hr*1.35, hx+hr*1.22, hy+hr*1.15], 150, 30, fill=coat, width=int(hr*0.55))

def cone(img, x, y, ang, length, spread=0.46, col=(255, 45, 25)):
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); od = ImageDraw.Draw(ov)
    pts = [(x, y)]
    for i in range(25):
        a = ang - spread + 2*spread*i/24
        pts.append((x + length*math.cos(a), y + length*math.sin(a)*0.62))
    od.polygon(pts, fill=col + (152,))
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    d.line([pts[0], pts[1]], fill=(255,255,255), width=5)
    d.line([pts[0], pts[-1]], fill=(255,255,255), width=5)
    d.line(pts[1:], fill=(255,255,255), width=4)

def mist(img, cx, cy, rx, ry, label=None, boundary=True, label_dx=0):
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); od = ImageDraw.Draw(ov)
    rng = random.Random(int(cx+cy))
    for i in range(26):
        ex = cx + rng.uniform(-rx, rx)*0.82; ey = cy + rng.uniform(-ry, ry)*0.8
        r = rng.uniform(34, 74)
        od.ellipse([ex-r, ey-r*0.45, ex+r, ey+r*0.45], fill=(255,255,255,150))
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    for i in range(40 if boundary else 0):  # dashed cyan boundary
        a0 = i/40*2*math.pi; a1 = a0 + 0.09
        d.line([(cx+rx*math.cos(a0), cy+ry*math.sin(a0)),
                (cx+rx*math.cos(a1), cy+ry*math.sin(a1))], fill=CYAN, width=4)
    if label:
        rr(d, [cx+label_dx-118, cy-ry-40, cx+label_dx+118, cy-ry-6], 8, (10,60,80), CYAN, 3)
        text(d, (cx+label_dx, cy-ry-23), label, F(19), CREAM, "mm")

def footprints(d, pts):
    """White flour prints, toes pointing BACK along travel (the trick)."""
    for i in range(len(pts)-1):
        (x0,y0),(x1,y1) = pts[i], pts[i+1]
        for t in (0.25, 0.75):
            x, y = x0+(x1-x0)*t, y0+(y1-y0)*t
            side = 9 if (i*2+int(t*4)) % 2 else -9
            ang = math.atan2(y1-y0, x1-x0)
            px, py = x - math.sin(ang)*side, y + math.cos(ang)*side*0.6
            # sole + toe dots at the BACK end = prints point the wrong way
            d.ellipse([px-19, py-11, px+19, py+11], fill=(255,255,255), outline=(170,140,100), width=2)
            bx, by = px - math.cos(ang)*15, py - math.sin(ang)*9
            for k in (-1, 0, 1):
                d.ellipse([bx+k*7-4, by-4, bx+k*7+4, by+4], fill=(255,255,255), outline=(170,140,100), width=1)

def chip(d, x, y, s, fill=(20,44,66)):
    f = F(20); wdt = d.textlength(s, font=f) + 24
    x = max(wdt/2 + 4, min(W - wdt/2 - 4, x))
    rr(d, [x-wdt/2, y-17, x+wdt/2, y+17], 9, fill, (255,255,255), 3)
    text(d, (x, y), s, f, CREAM, "mm")

def bunting(d):
    rng = random.Random(7)
    for (x0,y0,x1,y1) in [(0,96,360,150),(360,150,700,104),(700,104,1024,150)]:
        pts = [(x0+(x1-x0)*t, y0+(y1-y0)*t + 34*math.sin(math.pi*t)) for t in
               [i/24 for i in range(25)]]
        d.line(pts, fill=INK, width=3)
        for i in range(1, 24, 2):
            x, y = pts[i]
            c = [(220,60,60),(255,190,60),(20,150,140),(70,110,220)][i % 4]
            d.polygon([(x-13,y),(x+13,y),(x,y+28)], fill=c, outline=INK)

def headline(d, main, sub):
    d.rectangle([0, 0, W, 86], fill=(18, 40, 58))
    d.rectangle([0, 86, W, 92], fill=GOLD)
    sz = 37
    while d.textlength(main, font=F(sz)) > 1000 and sz > 20: sz -= 1
    text(d, (512, 28), main, F(sz), CREAM, "mm")
    sz2 = 22
    while d.textlength(sub, font=F(sz2)) > 1000 and sz2 > 14: sz2 -= 1
    text(d, (512, 64), sub, F(sz2), GOLD, "mm")

def rail(d, wary_name="MARA", wary="76% → 18%", cool="cools in 6s — stay in mist",
         moves=(("1 BANK", "seen 0% · keep $180"),
                ("2 CARRY", "seen 18% · caught=lose $360"),
                ("3 WAIT", "seen 0% · mist 2.6s · −$20")),
         scale="384 lv = 48×8 · 1,152 medals · 20 covers · bot 384/384"):
    d.rectangle([0, 566, W, H], fill=(18, 40, 58))
    d.rectangle([0, 566, W, 572], fill=GOLD)
    # WARY largest plate, left
    rr(d, [10, 578, 330, 632], 10, (122, 26, 26), GOLD, 3)
    text(d, (22, 596), f"WARY {wary}", F(26), CREAM, "lm")
    text(d, (22, 620), f"{wary_name} {cool}", F(17), GOLD, "lm")
    text(d, (344, 586), "NEXT MOVE", F(17), GOLD, "lm")
    x = 344
    for name, sub in moves:
        wdt = 218
        rr(d, [x, 600, x+wdt, 634], 8, CREAM, INK, 2)
        text(d, (x+8, 609), name, F(19), INK, "lm")
        text(d, (x+8, 626), sub, F(13), (90,40,40), "lm")
        x += wdt + 8
    # scale line sits in headline gap? put tiny right of NEXT MOVE label
    text(d, (1014, 586), scale, F(16), (190,220,235), "rm")

def base(seed=3, warm=0):
    img = Image.new("RGBA", (W, H), (255, 220, 180, 255))
    d = ImageDraw.Draw(img, "RGBA")
    plaza(d, random.Random(seed), warm)
    return img, d

def shot1():
    img, d = base(3)
    stall(d, 18, 118, 230, (205,48,48), "FLOUR · $2", [(250,240,210),(255,255,255),(240,220,180)])
    stall(d, 776, 112, 230, TEAL, "SPICES", [(230,120,40),(190,50,50),(240,180,60)])
    stall(d, 400, 104, 224, (70,110,200), "BREAD", [(230,170,90),(210,140,70),(250,200,120)])
    bunting(d)
    # EXIT gate, far right: the goal, plainly shown
    d.rectangle([946, 250, 1024, 470], fill=(30, 90, 90), outline=INK, width=4)
    d.rectangle([962, 320, 1012, 470], fill=(255, 236, 170), outline=INK, width=3)
    d.polygon([(940, 252), (985, 206), (1030, 252)], fill=(150, 40, 40), outline=INK)
    rr(d, [946, 262, 1024, 302], 7, GOLD, INK, 3)
    text(d, (985, 282), "EXIT →", F(26), INK, "mm")
    barrel(d, 262, 300); barrel(d, 716, 318)
    sack(d, 292, 372, 1.05, "FLOUR"); sack(d, 352, 398, 0.9)
    sack(d, 806, 386, 1.1, "FLOUR"); sack(d, 868, 410, 0.95); sack(d, 838, 330, 0.8)
    # belief trail: prints curve from player (left, in mist) to ghost (right sacks)
    footprints(d, [(330,470),(430,520),(545,528),(650,492),(745,452),(822,430)])
    # dashed ghost where MARA thinks you are
    gx, gy = 852, 452
    for i in range(28):
        a0 = i/28*2*math.pi
        d.line([(gx+44*math.cos(a0), gy-58+74*math.sin(a0)),
                (gx+44*math.cos(a0+0.12), gy-58+74*math.sin(a0+0.12))], fill=RED, width=5)
    d.ellipse([gx-20, gy-118, gx+20, gy-78], outline=RED, width=5)
    
    # wardens + cones (cone first, under bodies)
    cone(img, 612, 392, 0.18, 300)                    # MARA -> ghost
    cone(img, 196, 330, 0.95, 210, col=(255, 150, 30))  # TOLL down-right
    cone(img, 872, 300, 2.55, 190, col=(255, 150, 30))  # VESK left-down
    d = ImageDraw.Draw(img, "RGBA")
    footprints(d, [(330,470),(430,520),(545,528),(650,492),(745,452),(822,430)])
    for i in range(28):
        a0 = i/28*2*math.pi
        d.line([(gx+44*math.cos(a0), gy-58+74*math.sin(a0)),
                (gx+44*math.cos(a0+0.12), gy-58+74*math.sin(a0+0.12))], fill=RED, width=5)
    person(d, 196, 412, 148, (52,64,120), (70,140,255), "cap", face=1, broad=1.45, lantern=True)   # TOLL broad
    person(d, 612, 470, 176, (96,34,64), RED, "tall", face=1)                                       # MARA tall
    person(d, 872, 382, 132, (66,96,52), GOLD, "hood", face=-1, hunch=1)                            # VESK hunched
    chip(d, 196, 232, "TOLL wary 12% · away 0.8s")
    chip(d, 612, 262, "MARA wary 76% · turns 1.4s")
    chip(d, 880, 222, "VESK wary 31% · turns 2.1s")
    chip(d, 820, 300, "MARA thinks: HERE", (150, 26, 26))
    # player in mist, left-centre, big
    mist(img, 330, 462, 168, 74, "MIST → stall in 2.6s", label_dx=-84)
    d = ImageDraw.Draw(img, "RGBA")
    person(d, 330, 528, 168, TEAL, RED, "hood", face=1, sack_=True)
    mist(img, 330, 478, 150, 60, boundary=False)
    d = ImageDraw.Draw(img, "RGBA")
    chip(d, 178, 352, "YOU · hidden in mist", (10, 90, 70))
    # gold loot sack marker by player
    d.ellipse([392, 486, 430, 524], fill=GOLD, outline=INK, width=3)
    text(d, (411, 505), "$", F(26), INK, "ma")
    headline(d, "SHE HUNTS YOUR FLOUR PRINTS — YOU ARE NOT THERE",
             "Walk backwards through flour to the EXIT unseen · prints point the wrong way · seen 18%")
    rail(d)
    return img

def shot2():
    img, d = base(11)
    stall(d, 30, 126, 240, (70,110,200), "CHEESE", [(250,210,90),(240,190,70)])
    stall(d, 754, 120, 240, (205,48,48), "FLOUR · $2", [(255,255,255),(250,240,210)])
    stall(d, 392, 108, 240, (150,60,140), "FLOWERS", [(230,80,140),(255,190,60),(200,60,80)])
    bunting(d)
    sack(d, 120, 420, 1.1, "FLOUR"); sack(d, 186, 448, 0.9); barrel(d, 700, 360); barrel(d, 748, 384)
    footprints(d, [(210,500),(330,540),(470,520),(590,470),(690,440)])
    cone(img, 700, 400, 2.75, 300)
    cone(img, 250, 350, 0.55, 220, col=(255,150,30))
    d = ImageDraw.Draw(img, "RGBA")
    person(d, 250, 430, 150, (52,64,120), (70,140,255), "cap", face=1, broad=1.45, lantern=True)
    person(d, 700, 478, 176, (96,34,64), RED, "tall", face=-1)
    chip(d, 250, 252, "TOLL looks away 0.8s")
    chip(d, 700, 272, "MARA turns 1.4s")
    mist(img, 500, 486, 190, 80, "MIST → covers you in 1.2s")
    d = ImageDraw.Draw(img, "RGBA")
    person(d, 500, 552, 172, TEAL, RED, "hood", face=1, sack_=True)
    chip(d, 500, 352, "YOU · wary cooling 76% → 18%", (10,90,70))
    headline(d, "THE MIST IS MOVING — CROSS WITH IT, OR WAIT",
             "Mist bank drifts right · inside it wary cools 76% → 18% in 6s · seen 0%")
    rail(d, moves=(("1 CROSS", "seen 0% · ride mist, keep $360"),
                   ("2 DASH", "seen 64% · caught=lose $360"),
                   ("3 WAIT", "seen 0% · mist 4.0s · −$20")))
    return img

def shot3():
    img, d = base(23)
    stall(d, 18, 118, 230, TEAL, "SPICES", [(230,120,40),(190,50,50)])
    stall(d, 776, 118, 230, (205,48,48), "FLOUR · $2", [(255,255,255),(250,240,210)])
    stall(d, 400, 104, 224, (205,140,40), "HONEY", [(255,190,60),(240,160,40)])
    bunting(d)
    # three cover kinds labelled on scene: cart, fountain, awning shadow
    d.rectangle([120, 400, 320, 462], fill=(140,92,54), outline=INK, width=4)  # cart
    for wx in (150, 278):
        d.ellipse([wx, 448, wx+46, 494], outline=INK, width=7)
    sack(d, 150, 330, 0.95, "FLOUR"); sack(d, 222, 336, 0.9)
    chip(d, 220, 300, "COVER: flour cart")
    d.ellipse([452, 392, 620, 486], fill=(120,200,230), outline=(40,110,150), width=5)  # fountain
    d.ellipse([510, 360, 562, 420], fill=(170,225,245), outline=(40,110,150), width=4)
    for i in range(9):
        x = 470 + i*16
        d.arc([x, 330, x+40, 410], 200, 340, fill=(220,245,255), width=4)
    chip(d, 536, 312, "COVER: fountain spray")
    d.polygon([(700,470),(980,470),(930,540),(730,540)], fill=(60,60,90,120))
    chip(d, 840, 440, "COVER: awning shadow")
    footprints(d, [(220,510),(380,540),(536,505),(700,520),(840,505)])
    cone(img, 640, 350, 2.9, 240, col=(255,150,30))
    d = ImageDraw.Draw(img, "RGBA")
    person(d, 640, 428, 150, (66,96,52), GOLD, "hood", face=-1, hunch=1)
    chip(d, 640, 252, "VESK turns 2.1s")
    mist(img, 330, 500, 150, 62, "MIST → fountain in 3.4s")
    d = ImageDraw.Draw(img, "RGBA")
    person(d, 330, 556, 160, TEAL, RED, "hood", face=1, sack_=True)
    chip(d, 330, 372, "YOU · 20 cover kinds", (10,90,70))
    headline(d, "20 KINDS OF COVER — EVERY ONE PRICED IN SEEN-%",
             "Cart, fountain, shadow, mist, crowd… hide, cool wary, then carry · seen 9%")
    rail(d, wary="41% → 12%", cool="VESK cools in 4s — stay covered",
         moves=(("1 BANK", "seen 0% · keep $180"),
                ("2 CARRY", "seen 9% · caught=lose $360"),
                ("3 WAIT", "seen 0% · mist 3.4s · −$20")))
    return img

def shot4():
    img, d = base(31)
    stall(d, 18, 118, 230, (205,48,48), "FLOUR · $2", [(255,255,255),(250,240,210)])
    stall(d, 776, 112, 230, TEAL, "SPICES", [(230,120,40),(190,50,50)])
    stall(d, 400, 104, 224, (70,110,200), "BREAD", [(230,170,90),(210,140,70)])
    bunting(d)
    sack(d, 806, 386, 1.1, "FLOUR"); sack(d, 868, 410, 0.95)
    footprints(d, [(300,480),(440,525),(580,520),(710,478),(822,438)])
    gx, gy = 852, 452
    for i in range(28):
        a0 = i/28*2*math.pi
        d.line([(gx+44*math.cos(a0), gy-58+74*math.sin(a0)),
                (gx+44*math.cos(a0+0.12), gy-58+74*math.sin(a0+0.12))], fill=RED, width=5)
    chip(d, 852, 300, "MARA searched HERE — empty", (150,26,26))
    cone(img, 700, 410, 0.25, 230, col=(255,150,30))
    d = ImageDraw.Draw(img, "RGBA")
    person(d, 700, 486, 168, (96,34,64), RED, "tall", face=1)
    chip(d, 700, 292, "MARA wary 18% · giving up")
    mist(img, 300, 470, 160, 72, "MIST → gate in 2.0s")
    d = ImageDraw.Draw(img, "RGBA")
    person(d, 300, 536, 172, TEAL, RED, "hood", face=1, sack_=True)
    chip(d, 300, 340, "YOU · UNSEEN · grade S", (10,90,70))
    # grade medallion
    d.ellipse([452, 300, 572, 420], fill=GOLD, outline=INK, width=5)
    d.ellipse([466, 314, 558, 406], outline=(160,110,20), width=4)
    text(d, (512, 348), "S", F(64), INK, "ma")
    text(d, (512, 396), "UNSEEN", F(20), INK, "ma")
    headline(d, "UNSEEN — SHE SEARCHED THE WRONG SACKS",
             "384 levels · 1,152 medals · bot proves every square unseen · wary peak 18%")
    rail(d, wary="18% → 0%", cool="MARA cools in 3s — walk out",
         moves=(("1 BANK", "seen 0% · keep $360"),
                ("2 CARRY", "seen 4% · caught=lose $720"),
                ("3 WAIT", "seen 0% · mist 2.0s · −$20")))
    return img

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "screenshots")
    os.makedirs(out, exist_ok=True)
    for name, fn in [("1-the-flour-market.jpg", shot1), ("2-mist-crossing.jpg", shot2),
                     ("3-twenty-covers.jpg", shot3), ("4-unseen-grade-s.jpg", shot4)]:
        img = fn().convert("RGB")
        p = os.path.join(out, name)
        img.save(p, quality=86)
        print(name, img.size, os.path.getsize(p))
