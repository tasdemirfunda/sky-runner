"""Generate simple shape-based sprites and WAV sounds."""
from PIL import Image, ImageDraw
import math, array, wave, os

IMG = "/home/claude/runner/images"
SND = "/home/claude/runner/sounds"
os.makedirs(IMG, exist_ok=True)
os.makedirs(SND, exist_ok=True)

TRANS = (0, 0, 0, 0)

def new(w, h):
    return Image.new("RGBA", (w, h), TRANS)

# ── HERO sprite sheet: 4 run frames + 2 jump frames ──────────────────
# Hero = blue square body with two leg rectangles
def draw_hero_frame(d, ox, oy, leg_phase, jumping=False):
    # body
    d.rectangle([ox+4, oy+4, ox+28, ox+28], fill=(80, 120, 220))
    # visor stripe
    d.rectangle([ox+8, oy+9, ox+24, oy+14], fill=(150, 210, 255))
    if jumping:
        # legs tucked up
        d.rectangle([ox+7,  oy+28, ox+13, oy+34], fill=(60, 90, 180))
        d.rectangle([ox+19, oy+28, ox+25, oy+34], fill=(60, 90, 180))
    else:
        lo = int(math.sin(leg_phase) * 5)
        ro = int(math.sin(leg_phase + math.pi) * 5)
        d.rectangle([ox+7,  oy+28, ox+13, oy+34+lo], fill=(60, 90, 180))
        d.rectangle([ox+19, oy+28, ox+25, oy+34+ro], fill=(60, 90, 180))

# run sheet: 4 frames wide
FW, FH = 32, 40
run_sheet = new(FW*4, FH)
d = ImageDraw.Draw(run_sheet)
for i in range(4):
    draw_hero_frame(d, i*FW, 0, i * math.pi/2)
run_sheet.save(f"{IMG}/hero_run.png")

# jump sheet: 2 frames
jump_sheet = new(FW*2, FH)
d = ImageDraw.Draw(jump_sheet)
for i in range(2):
    draw_hero_frame(d, i*FW, 0, 0, jumping=True)
jump_sheet.save(f"{IMG}/hero_jump.png")

# idle sheet: 4 frames (subtle bob)
idle_sheet = new(FW*4, FH)
d = ImageDraw.Draw(idle_sheet)
for i in range(4):
    by = 1 if i in (1,2) else 0
    draw_hero_frame(d, i*FW, by, 0)
idle_sheet.save(f"{IMG}/hero_idle.png")

print("Hero sprites done.")

# ── ENEMY 1 – Goblin: green circle with eyes, 4 walk frames ──────────
GW, GH = 32, 36
gob = new(GW*4, GH)
d = ImageDraw.Draw(gob)
for i in range(4):
    ox = i*GW
    lo = int(math.sin(i*math.pi/2)*4)
    ro = int(math.sin(i*math.pi/2+math.pi)*4)
    # legs
    d.rectangle([ox+6,  25, ox+12, 34+lo], fill=(50,120,50))
    d.rectangle([ox+20, 25, ox+26, 34+ro], fill=(50,120,50))
    # body circle
    d.ellipse([ox+2, 2, ox+30, 28], fill=(80,160,80))
    # eyes
    d.ellipse([ox+8,  8, ox+14, 14], fill=(255,60,60))
    d.ellipse([ox+18, 8, ox+24, 14], fill=(255,60,60))
    # teeth
    d.rectangle([ox+11,18, ox+13,22], fill=(240,240,220))
    d.rectangle([ox+19,18, ox+21,22], fill=(240,240,220))
gob.save(f"{IMG}/goblin_walk.png")

gob_idle = new(GW*2, GH)
d = ImageDraw.Draw(gob_idle)
for i in range(2):
    ox = i*GW; by = i
    d.rectangle([ox+6,  25+by, ox+12, 34+by], fill=(50,120,50))
    d.rectangle([ox+20, 25+by, ox+26, 34+by], fill=(50,120,50))
    d.ellipse([ox+2, 2+by, ox+30, 28+by], fill=(80,160,80))
    d.ellipse([ox+8,  8+by, ox+14, 14+by], fill=(255,60,60))
    d.ellipse([ox+18, 8+by, ox+24, 14+by], fill=(255,60,60))
    d.rectangle([ox+11,18+by, ox+13,22+by], fill=(240,240,220))
    d.rectangle([ox+19,18+by, ox+21,22+by], fill=(240,240,220))
gob_idle.save(f"{IMG}/goblin_idle.png")

print("Goblin sprites done.")

# ── ENEMY 2 – Bat: purple diamond shape, 4 flap frames ───────────────
BW, BH = 40, 24
bat = new(BW*4, BH)
d = ImageDraw.Draw(bat)
for i in range(4):
    ox = i*BW
    wf = int(math.sin(i*math.pi/2)*6)
    # left wing
    d.polygon([ox+18,12, ox+2,4+wf, ox+2,18+wf//2, ox+16,16], fill=(130,80,160))
    # right wing
    d.polygon([ox+22,12, ox+38,4+wf, ox+38,18+wf//2, ox+24,16], fill=(130,80,160))
    # body
    d.ellipse([ox+14,6, ox+26,20], fill=(90,50,120))
    # eyes
    d.ellipse([ox+16,9,  ox+19,12], fill=(255,100,100))
    d.ellipse([ox+21,9,  ox+24,12], fill=(255,100,100))
bat.save(f"{IMG}/bat_fly.png")
bat.save(f"{IMG}/bat_idle.png")
print("Bat sprites done.")

# ── COIN: 4 spin frames ───────────────────────────────────────────────
CW, CH = 20, 20
coin = new(CW*4, CH)
d = ImageDraw.Draw(coin)
for i in range(4):
    cx = i*CW + CW//2
    w = max(2, int(8*abs(math.cos(i*math.pi/2))))
    d.ellipse([cx-w, 2, cx+w, 18], fill=(255,210,50))
    if w > 3:
        d.ellipse([cx-w+2, 4, cx+w-2, 10], fill=(255,240,150))
coin.save(f"{IMG}/coin.png")
print("Coin sprites done.")

# ── BACKGROUND: dark scrolling sky ───────────────────────────────────
import random; random.seed(7)
bg = Image.new("RGBA", (800, 600), (12,8,28,255))
d = ImageDraw.Draw(bg)
for row in range(600):
    t = row/600
    r,g,b = int(12+t*18), int(8+t*12), int(28+t*25)
    d.rectangle([0,row,800,row+1], fill=(r,g,b,255))
# moon
d.ellipse([660,30,720,90], fill=(240,235,200,255))
d.ellipse([675,30,720,75], fill=(18,12,38,255))
# stars
for _ in range(180):
    sx,sy = random.randint(0,800),random.randint(0,280)
    br = random.randint(160,255)
    d.rectangle([sx,sy,sx+1,sy+1], fill=(br,br,br,255))
# ground strip
d.rectangle([0,540,800,600], fill=(35,25,15,255))
d.rectangle([0,540,800,545], fill=(60,45,25,255))
bg.save(f"{IMG}/background.png")
print("Background done.")

# ── SOUNDS ────────────────────────────────────────────────────────────
RATE = 22050

def make_wav(path, gen, dur):
    n = int(RATE*dur)
    buf = array.array('h')
    for i in range(n):
        v = max(-32767, min(32767, int(gen(i/RATE, i, n))))
        buf.append(v)
    with wave.open(path,'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2)
        wf.setframerate(RATE); wf.writeframes(buf.tobytes())

make_wav(f"{SND}/jump.wav",
    lambda t,i,n: 28000*math.exp(-4*t)*math.sin(2*math.pi*(300+500*i/n)*t), 0.25)

make_wav(f"{SND}/coin.wav",
    lambda t,i,n: 26000*math.exp(-8*(t%(0.1)))*math.sin(2*math.pi*[523,784,1047][min(i//(n//3),2)]*t), 0.3)

make_wav(f"{SND}/hit.wav",
    lambda t,i,n: 30000*math.exp(-12*t)*math.sin(2*math.pi*(150-80*i/n)*t), 0.2)

make_wav(f"{SND}/death.wav",
    lambda t,i,n: 26000*math.exp(-2*t)*math.sin(2*math.pi*(380-320*i/n)*t), 0.7)

make_wav(f"{SND}/win.wav",
    lambda t,i,n: 24000*math.exp(-3*(t%0.15))*math.sin(2*math.pi*[523,659,784,1047][min(i//(n//4),3)]*t), 0.6)

# loopable bgm: simple arpeggio
def bgm(t,i,n):
    notes=[220,277,330,392,330,277]
    f=notes[int(t/0.25)%len(notes)]
    return 12000*(0.6+0.4*math.sin(2*math.pi*1.5*t))*math.sin(2*math.pi*f*t)
make_wav(f"{SND}/music.wav", bgm, 6.0)

print("Sounds done.\n✅ All assets ready!")
