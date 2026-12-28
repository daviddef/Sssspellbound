"""Turn the renders into the small pictures in img/.
usage: python tools/pack.py MONSTER_DIR WORLD_DIR SMALL_DIR"""
import sys, os
from PIL import Image, ImageFilter
mon, world, small = sys.argv[1:4]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img'); os.makedirs(out, exist_ok=True)
DARK = {'r3': (.42, .56, .74), 'r4': (.72, .72, .72), 'r5': (.45, .42, .6)}
def save(im, name, q): im.save(f'{out}/{name}.webp', quality=q, method=4)
for i in range(50):
    if not os.path.exists(f'{mon}/{i}-wow.png'): continue
    P = [Image.open(f'{mon}/{i}-{p}.png').convert('RGBA') for p in ('idle', 'blink', 'wow')]
    b = [p.getchannel('A').point(lambda a: 255 if a > 12 else 0).getbbox() for p in P]; x0, y0, x1, y1 = min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b)
    n = max(x1-x0, y1-y0)+8; cx = (x0+x1)//2; box = (cx-n//2, y1+4-n, cx-n//2+n, y1+4)    # square, feet at the bottom
    P = [p.crop(box).resize((360, 360), Image.LANCZOS) for p in P]; save(P[0], f'm{i}', 82); s = Image.new('RGBA', (720, 360)); s.paste(P[1], (0, 0)); s.paste(P[2], (360, 0)); save(s, f'm{i}x', 80)
for d, names in ((world, ['w%d' % i for i in range(6)]+['p%d' % i for i in range(6)]), (small, ['b%d' % i for i in range(6)]+['r%d' % i for i in range(6)]+['c0'])):
    for n in names:
        if os.path.exists(f'{d}/{n}.png'):
            im = Image.open(f'{d}/{n}.png').convert('RGBA' if n[0] in 'rc' else 'RGB')
            if n[0] == 'p': im = im.filter(ImageFilter.GaussianBlur(im.width/380))    # a little out of focus, like a camera, so the words and Sssid stand out
            if n in DARK:    # these rocks were too close to the colour of their ground to see in time
                r, g, b, al = im.split(); im = Image.merge('RGBA', [c.point(lambda v, k=k: int(v*k)) for c, k in zip((r, g, b), DARK[n])]+[al])
            save(im, n, 80)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024, 'KB in', len(os.listdir(out)), 'files')
