"""Turn the renders into the small pictures in img/.
usage: python tools/pack.py MONSTER_DIR WORLD_DIR SMALL_DIR CRITTER_DIR [ICON_DIR]   (a folder without a picture leaves that picture as it is)"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
mon, world, small, crit = sys.argv[1:5]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img'); os.makedirs(out, exist_ok=True)
DARK = {'r3': (.42, .56, .74), 'r4': (.72, .72, .72), 'r5': (.45, .42, .6)}
def save(im, name, q): im.save(f'{out}/{name}.webp', quality=q, method=4)
def faces(i, blink, wow):
    """Blinking and shouting faces, five monsters to a picture: the Claude page holds at most 512 files."""
    f = f'{out}/x{i//5}.webp'; s = Image.open(f).convert('RGBA') if os.path.exists(f) else Image.new('RGBA', (720, 1800)); y = i%5*360
    s.paste(blink, (0, y)); s.paste(wow, (360, y)); save(s, f'x{i//5}', 80)
for i in range(115):
    if not os.path.exists(f'{mon}/{i}-wow.png'): continue
    P = [Image.open(f'{mon}/{i}-{p}.png').convert('RGBA') for p in ('idle', 'blink', 'wow')]
    b = [p.getchannel('A').point(lambda a: 255 if a > 12 else 0).getbbox() for p in P]; x0, y0, x1, y1 = min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b)
    n = max(x1-x0, y1-y0)+8; cx = (x0+x1)//2; box = (cx-n//2, y1+4-n, cx-n//2+n, y1+4)    # square, feet at the bottom
    P = [p.crop(box).resize((360, 360), Image.LANCZOS) for p in P]; save(P[0], f'm{i}', 82); faces(i, P[1], P[2])
def night(im):
    """moonlight: dark places turn blue and a little brighter, lamps and windows stay warm"""
    a = np.asarray(im.convert('RGB'), np.float32)/255; l = (a*[.3, .55, .15]).sum(2, keepdims=True); warm = np.clip((a[..., :1]-.55)/.25, 0, 1); b = (a*.5+l*np.array([.42, .62, 1.05])*.5)*1.25+np.array([.008, .018, .045]); return Image.fromarray((np.clip(b*(1-warm)+a*warm, 0, 1)*255).astype(np.uint8))
for n in [a+str(i)+t for a in 'wp' for i in range(8) for t in ('', 'e', 'n', 'k')]:
    f = f'{world}/{n}.png'
    if not os.path.exists(f): continue
    im = Image.open(f).convert('RGB')
    if n[-1] == 'k':    # leaves get a soft edge, so the picture bends there instead of tearing
        im = im.resize((480, round(480*im.height/im.width)), Image.BILINEAR); r, g, b = im.split(); save(Image.merge('RGB', (r, g.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(4)), b)), n, 70)
    else:
        im = night(im) if n[-1] == 'n' else im
        if n[1] == '1' and n[-1] in 'en': im = im.point([int(255*(v/255)**.72) for v in range(256)]*3)    # it is dark under the trees
        save(im, n, 76)
for i in range(13):
    if os.path.exists(f'{crit}/a{i}.png'): save(Image.open(f'{crit}/a{i}.png'), f'a{i}', 80)
for i in range(4):
    f = f'{(sys.argv+[""]*2)[5]}/i{i}.png'
    if os.path.exists(f):
        im = Image.open(f).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 12 else 0).getbbox()); n = max(im.size); q = Image.new('RGBA', (n, n)); q.paste(im, ((n-im.width)//2, n-im.height)); save(q.resize((216, 216), Image.LANCZOS), f'i{i}', 86)
for d, names in ((small, ['b%d' % i for i in range(8)]+['r%d' % i for i in range(8)]+['c0']),):
    for n in names:
        if os.path.exists(f'{d}/{n}.png'):
            im = Image.open(f'{d}/{n}.png').convert('RGBA' if n[0] in 'rc' else 'RGB')
            if n in DARK:    # these rocks were too close to the colour of their ground to see in time
                r, g, b, al = im.split(); im = Image.merge('RGBA', [c.point(lambda v, k=k: int(v*k)) for c, k in zip((r, g, b), DARK[n])]+[al])
            save(im, n, 80)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024, 'KB in', len(os.listdir(out)), 'files')
