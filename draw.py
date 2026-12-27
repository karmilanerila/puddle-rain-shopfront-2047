from PIL import Image, ImageDraw, ImageFont
import math, random
S = 3
W, H = 600*S, 800*S
img = Image.new("RGB", (W, H), (18, 32, 64))
d = ImageDraw.Draw(img, "RGBA")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(n): return ImageFont.truetype(FB, int(n*S))
def xy(p): return [(x*S, y*S) for x, y in p]
def rr(box, r, **kw): d.rounded_rectangle([box[0]*S, box[1]*S, box[2]*S, box[3]*S], radius=r*S, **kw)
def ell(box, **kw): d.ellipse([box[0]*S, box[1]*S, box[2]*S, box[3]*S], **kw)
def line(p, fill, w=3): d.line(xy(p), fill=fill, width=int(w*S))
def text(c, s, n, fill, anchor="mm", spacing=0):
    d.text((c[0]*S, c[1]*S), s, font=font(n), fill=fill, anchor=anchor)

# sky gradient
for y in range(H):
    t = y/H
    r = int(16 + 30*t); g = int(30 + 62*t); b = int(70 + 60*t)
    d.line([(0, y), (W, y)], fill=(r, g, b))
random.seed(27)
for _ in range(70):
    x, y = random.uniform(0, 600), random.uniform(0, 300)
    r = random.uniform(1, 2.4)
    ell((x-r, y-r, x+r, y+r), fill=(255, 244, 200, random.randint(70, 170)))
# moon
ell((492, 42, 552, 102), fill=(255, 236, 170))
ell((512, 34, 566, 94), fill=(24, 44, 88))

# distant rooftops silhouettes
for x, w, h in [(0, 90, 210), (500, 100, 240), (28, 70, 150), (468, 64, 160)]:
    d.rectangle([x*S, (640-h)*S, (x+w)*S, 640*S], fill=(14, 26, 54, 160))

# pavement
d.rectangle([0, 640*S, W, H], fill=(38, 52, 84))
for i, y in enumerate(range(656, 800, 30)):
    line([(0, y), (600, y)], (58, 76, 112), 2)
for x in range(-200, 801, 92):
    line([(x, 640), (x-60, 800)], (58, 76, 112), 2)
line([(0, 640), (600, 640)], (120, 170, 210), 4)

# raindrop building: pointed top, round bottom (Catmull-Rom through control pts)
ctrl = [(300, 56), (342, 128), (402, 232), (442, 352), (448, 468), (408, 578),
        (342, 640), (258, 640), (192, 578), (152, 468), (158, 352), (198, 232), (258, 128)]
def smooth(p, n=14):
    out = []
    m = len(p)
    for i in range(m):
        p0, p1, p2, p3 = p[i-1], p[i], p[(i+1) % m], p[(i+2) % m]
        for j in range(n):
            t = j/n; t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1[k]) + (-p0[k]+p2[k])*t + (2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2
                                  + (-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in (0, 1)))
    return out
pts = smooth(ctrl)
cx = 300
d.polygon(xy(pts), fill=(64, 150, 205, 255))
# warm interior, masked to inset drop
pts2 = [(cx+(x-cx)*0.905, 118+(y-118)*0.945) for x, y in pts]
layer = Image.new("RGB", (W, H), (255, 198, 112))
ld = ImageDraw.Draw(layer)
for i in range(34):
    y0 = int((100+i*16)*S)
    t = i/33
    ld.rectangle([0, y0, W, y0+int(16*S)],
                 fill=(int(110+145*t), int(195-5*t), int(232-127*t)))
mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).polygon(xy(pts2), fill=255)
img.paste(layer, (0, 0), mask)
d = ImageDraw.Draw(img, "RGBA")
d.polygon(xy(pts), outline=(255, 240, 200), width=int(7*S))
d.polygon(xy(pts2), outline=(255, 255, 255, 110), width=int(3*S))

# shelves with bottled weather (inside drop, below sign)
def bottle(x, y, w, h, body, kind):
    rr((x, y, x+w, y+h), 9, fill=body, outline=(255, 248, 225), width=int(3*S))
    rr((x+w*0.34, y-11, x+w*0.66, y+2), 3, fill=(120, 72, 40))
    if kind == "cloud":
        ell((x+7, y+h*0.38, x+w-7, y+h*0.72), fill=(255, 255, 255))
        ell((x+w*0.3, y+h*0.26, x+w*0.72, y+h*0.58), fill=(255, 255, 255))
    elif kind == "bolt":
        d.polygon(xy([(x+w*0.56, y+10), (x+w*0.3, y+h*0.55), (x+w*0.48, y+h*0.55),
                      (x+w*0.4, y+h-10), (x+w*0.72, y+h*0.42), (x+w*0.52, y+h*0.42)]),
                  fill=(255, 214, 64))
    elif kind == "rainbow":
        for j, c in enumerate([(240, 90, 90), (250, 170, 60), (250, 225, 90), (90, 200, 130), (90, 150, 240)]):
            d.arc([(x+6+j*4)*S, (y+12+j*4)*S, (x+w-6-j*4)*S, (y+h-4-j*4)*S], 180, 360, fill=c, width=int(4*S))
    elif kind == "snow":
        for dx, dy in [(0.3, 0.35), (0.62, 0.3), (0.45, 0.58), (0.7, 0.66), (0.28, 0.72)]:
            px, py = x+w*dx, y+h*dy
            for a in (0, 60, 120):
                line([(px-6*math.cos(math.radians(a)), py-6*math.sin(math.radians(a))),
                      (px+6*math.cos(math.radians(a)), py+6*math.sin(math.radians(a)))], (255, 255, 255), 2.4)
    elif kind == "sun":
        ell((x+w*0.28, y+h*0.3, x+w*0.72, y+h*0.74), fill=(255, 205, 60))
        for a in range(0, 360, 45):
            line([(x+w/2+15*math.cos(math.radians(a)), y+h*0.52+15*math.sin(math.radians(a))),
                  (x+w/2+21*math.cos(math.radians(a)), y+h*0.52+21*math.sin(math.radians(a)))], (255, 170, 40), 3)
    elif kind == "rain":
        for dx in (0.3, 0.5, 0.7):
            for dy in (0.3, 0.55):
                line([(x+w*dx, y+h*dy), (x+w*dx-5, y+h*dy+13)], (140, 220, 255), 3.4)

shelves = [(392, [("cloud", (120, 200, 240)), ("bolt", (70, 90, 170)), ("rainbow", (200, 235, 255))]),
           (486, [("snow", (110, 170, 230)), ("sun", (255, 240, 200)), ("rain", (80, 140, 210))])]
rr((156, 296, 444, 514), 34, fill=(255, 196, 110, 235), outline=(255, 248, 225, 200), width=int(4*S))
for sy, items in shelves:
    for i, (kind, col) in enumerate(items):
        bottle(168+i*96, sy-64, 62, 64, col, kind)
    rr((150, sy, 450, sy+10), 4, fill=(122, 74, 42))

# sign band
rr((136, 188, 464, 278), 26, fill=(16, 34, 72), outline=(255, 214, 120), width=int(5*S))
text((300, 224), "PUDDLE & RAIN", 36, (255, 240, 200))
text((300, 258), "B O T T L E D   W E A T H E R", 16, (150, 225, 255))
# hanging mini weather jars in the dome
for hx, hy, kind, col in [(248, 146, "rain", (150, 215, 250)), (352, 146, "cloud", (190, 230, 250))]:
    line([(hx, 108), (hx, hy)], (122, 74, 42), 3)
    bottle(hx-21, hy, 42, 46, col, kind)

# glass highlight streaks
line([(196, 330), (168, 520)], (255, 255, 255, 130), 13)
line([(222, 320), (202, 470)], (255, 255, 255, 90), 7)
line([(420, 350), (438, 500)], (255, 255, 255, 70), 8)

# door with number
rr((252, 516, 348, 648), 44, fill=(24, 52, 96), outline=(255, 240, 200), width=int(5*S))
rr((266, 532, 334, 648), 34, fill=(255, 176, 92))
ell((282, 548, 318, 584), fill=(255, 240, 200))
text((300, 567), "27", 25, (24, 52, 96))
ell((322, 600, 334, 612), fill=(24, 52, 96))
# step
rr((238, 648, 362, 664), 6, fill=(90, 110, 150))
rr((368, 528, 428, 556), 14, fill=(240, 110, 100), outline=(255, 248, 225), width=int(3*S))
text((398, 543), "OPEN", 16, (255, 248, 225))
# cat silhouette sitting by the step, tail curled
ell((388, 606, 432, 650), fill=(20, 30, 58))
ell((394, 578, 426, 610), fill=(20, 30, 58))
d.polygon(xy([(396, 586), (398, 566), (410, 580)]), fill=(20, 30, 58))
d.polygon(xy([(424, 586), (422, 566), (410, 580)]), fill=(20, 30, 58))
d.arc([420*S, 612*S, 462*S, 652*S], 300, 130, fill=(20, 30, 58), width=int(7*S))
ell((402, 592, 407, 598), fill=(255, 220, 130))
ell((414, 592, 419, 598), fill=(255, 220, 130))

# clouds at shoulders raining only on the shop
def cloud(cx_, cy_, s_):
    for dx, dy, r in [(-38, 6, 26), (-12, -8, 32), (18, -6, 30), (42, 8, 22), (0, 12, 30)]:
        ell((cx_+dx*s_-r*s_, cy_+dy*s_-r*0.72*s_, cx_+dx*s_+r*s_, cy_+dy*s_+r*0.72*s_), fill=(245, 250, 255))
    rr((cx_-58*s_, cy_-2*s_, cx_+58*s_, cy_+24*s_), 16, fill=(245, 250, 255))
cloud(118, 150, 1.0)
cloud(482, 150, 1.0)
cloud(300, 66, 0.72)
for x0 in (58, 84, 110, 490, 516, 542):
    for y0 in range(196, 620, 54):
        line([(x0, y0), (x0-9, y0+26)], (150, 220, 255, 210), 4)
for x0 in (268, 292, 316, 340):
    line([(x0, 96), (x0-7, 118)], (150, 220, 255, 180), 3.4)

# puddles with reflection streaks
for (px, py, pw) in [(150, 712, 250), (430, 736, 270), (300, 688, 190)]:
    ell((px-pw/2, py-20, px+pw/2, py+20), fill=(70, 140, 200, 200))
    ell((px-pw/2+8, py-15, px+pw/2-8, py+15), fill=(96, 175, 230, 170))
d.polygon(xy([(300, 764), (262, 724), (252, 696), (348, 696), (338, 724)]), fill=(255, 210, 140, 55))
for i, (x, y, w, c) in enumerate([(120, 706, 70, (255, 214, 120)), (210, 720, 46, (150, 225, 255)),
                                   (380, 730, 80, (255, 214, 120)), (470, 744, 52, (255, 150, 130)),
                                   (262, 686, 76, (255, 240, 200)), (150, 726, 34, (140, 230, 190))]):
    line([(x, y), (x+w, y)], c+(200,), 5)
# ripples
for (px, py) in [(110, 716), (488, 728), (330, 752)]:
    for r in (10, 18, 26):
        d.arc([(px-r)*S, (py-r*0.36)*S, (px+r)*S, (py+r*0.36)*S], 0, 360, fill=(200, 235, 255, 190), width=int(2.4*S))

# planters with mini umbrellas flanking the door
for lx, col in [(96, (240, 110, 100)), (504, (90, 200, 170))]:
    d.polygon(xy([(lx-34, 640), (lx+34, 640), (lx+24, 600), (lx-24, 600)]), fill=(122, 74, 42))
    rr((lx-38, 592, lx+38, 606), 5, fill=(150, 92, 52))
    line([(lx, 600), (lx, 540)], (240, 240, 230), 5)
    d.pieslice([(lx-52)*S, 492*S, (lx+52)*S, 596*S], 180, 360, fill=col)
    for a in (-40, -20, 0, 20, 40):
        line([(lx, 544), (lx+a*1.28, 544-abs(a)*0.32)], (255, 255, 255, 120), 2.4)
    ell((lx-5, 486, lx+5, 496), fill=(255, 240, 200))

out = img.resize((600, 800), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("saved", out.size)
