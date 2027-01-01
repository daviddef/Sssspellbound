"""Redraw the rendered pictures for the cartoon look: flat colour in a few tones, with an ink line round every shape.
usage: python tools/toonify.py            needs pillow, numpy and opencv-python-headless
Reads img/m0-22, x0-22, k0, g0, c0. Writes img/n0-22 (monsters standing), y0-22 (eyes shut, arms up), and kt, gt, ct."""
import os, sys, numpy as np, cv2; cv2.setNumThreads(1)
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../img/')

def toon(im, line=5, inner=1, tones=4, sat=1.35, sp=11, sr=42):
    """one picture with a see-through background"""
    a = np.asarray(im.convert('RGBA')).astype(np.float32); al = a[..., 3]/255; rgb = a[..., :3]
    # carry the colours past the edge, so that the background never bleeds in
    solid = (al > .5).astype(np.uint8); fill = cv2.inpaint(rgb.astype(np.uint8), (1-solid)*255*(cv2.dilate(solid, np.ones((13, 13)))), 3, cv2.INPAINT_TELEA); fill[cv2.dilate(solid, np.ones((13, 13))) == 0] = 128
    s = cv2.pyrMeanShiftFiltering(cv2.cvtColor(fill, cv2.COLOR_RGB2BGR), sp, sr); s = cv2.medianBlur(cv2.medianBlur(s, 7), 5)
    lab = cv2.cvtColor(s.astype(np.float32)/255, cv2.COLOR_BGR2LAB); L = lab[..., 0]; step = 100/(tones*2)
    q = np.round(L/step)*step; L2 = np.clip(L*.35+q*.65, 0, 100); L2 = np.where(L > 30, np.clip(8+L2*1.04, 0, 100), np.where(L > 22, L2, L*.7)); lab[..., 0] = L2; lab[..., 1:] *= sat
    out = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1)
    ink = np.array([43, 26, 44], np.float32)/255
    if inner:   # lines inside, where one colour meets another
        g = cv2.GaussianBlur(s, (0, 0), 1.2); lb = cv2.cvtColor(g.astype(np.float32)/255, cv2.COLOR_BGR2LAB); e = np.zeros(L.shape, np.float32)
        for c, w in ((0, .55), (1, 1), (2, .8)):
            gx = cv2.Sobel(lb[..., c], cv2.CV_32F, 1, 0, ksize=3)/8; gy = cv2.Sobel(lb[..., c], cv2.CV_32F, 0, 1, ksize=3)/8; e += w*np.hypot(gx, gy)
        k = np.clip((e-7)/4, 0, 1)*.85*inner; k = cv2.GaussianBlur(k, (0, 0), .6)[..., None]; out = out*(1-k)+ink*k
    big = cv2.GaussianBlur(cv2.dilate(solid*255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (line*2+1, line*2+1))), (0, 0), .9)/255.
    ins = cv2.GaussianBlur(cv2.erode(solid*255, np.ones((2, 2))), (0, 0), .8)[..., None]/255.
    return Image.fromarray(np.dstack([(out*ins+ink*(1-ins))*255, big*255]).clip(0, 255).astype(np.uint8), 'RGBA')

def cells(name, w, h, **k):
    """a sheet, one cell at a time, so that no line crosses into the next cell"""
    im = Image.open(D+name).convert('RGBA'); o = Image.new('RGBA', im.size)
    for y in range(0, im.height, h):
        for x in range(0, im.width, w): o.paste(toon(im.crop((x, y, min(x+w, im.width), min(y+h, im.height))), **k), (x, y))
    return o

save = lambda im, n: im.save(D+n, quality=84, method=6)
def pair(k): save(cells(f'm{k}.webp', 360, 360), f'n{k}.webp'); save(cells(f'x{k}.webp', 360, 360), f'y{k}.webp')

if __name__ == '__main__':
    if os.path.exists(D+'m114.webp'):   # once: five standing monsters to a file
        for k in range(23):
            o = Image.new('RGBA', (360, 1800))
            for j in range(5): o.paste(Image.open(D+f'm{k*5+j}.webp').convert('RGBA'), (0, j*360))
            o.save(D+f'tmp{k}.png')
        for i in range(115): os.remove(D+f'm{i}.webp')
        for k in range(23): Image.open(D+f'tmp{k}.png').save(D+f'm{k}.webp', quality=88, method=6); os.remove(D+f'tmp{k}.png')
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4) as q: list(q.map(pair, range(23)))
    im = cells('k0.webp', 300, 360, line=4)
    save(im, 'kt.webp'); save(cells('g0.webp', 260, 260, line=2, inner=.4), 'gt.webp'); save(cells('c0.webp', 480, 480, line=7), 'ct.webp')
