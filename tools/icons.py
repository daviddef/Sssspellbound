"""Render the pictures on the main screen: letter blocks, a coiled snake, a treasure chest, a clipboard and a game controller (kept inside toon.js).  pip install bpy pillow
usage: python tools/icons.py OUT_DIR SIZE SAMPLES [index ...]   (img/i0.webp and so on)"""
import bpy, math, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import critters as K
from monsters import mat, obj, ball, tube
S, C, PI = math.sin, math.cos, math.pi
def box(loc, size, m, bev=.06, rot=(0, 0, 0)):
    x, y, z = (q/2 for q in size); v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    o = obj('box', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False); o.location = loc; o.rotation_euler = rot
    k = o.modifiers.new('b', 'BEVEL'); k.width = bev; k.segments = 5; return o
def letter(t, o, size, m):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.extrude = .03; c.offset = .02; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m)
    q = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(q); q.parent = o; q.location = (0, -.5, 0); q.rotation_euler = (PI/2, 0, 0)
def words():
    wh = mat('wh', '#fffdf4', .35, .1, .4)
    for t, col, p, r in (('a', '#e5285f', (-.56, 0, .5), .16), ('b', '#2487d8', (.56, .05, .5), -.2), ('c', '#f0a512', (0, 0, 1.5), .08)): letter(t, box(p, (1, 1, 1), mat(t, col, .3, .05, .5), .12, (0, 0, r)), 1.05, wh)
def snake():
    a = mat('a', '#ff6a3d', .3, .15, .5); b = mat('b', '#ffd9a0', .4, .1, .3); k = mat('k', '#c23a1e', .35, .1, .4); P = []; R = []
    for i in range(33): t = i/32; q = t*4.6*PI-.9; r = 1.0-.42*t; P.append((C(q)*r, S(q)*r*.9, .26+t*.95)); R.append(.05+.25*min(1, t*5))
    x, y, z = P[-1]; P += [(-.1, -.25, 1.55), (.02, -.5, 1.8)]; R += [.27, .25]; tube('body', P, R, a, 28, 8); ball('head', (.05, -.6, 1.95), (.46, .5, .36), a, 48); ball('jaw', (.05, -.68, 1.82), (.4, .44, .22), b, 40)
    for i in range(3, 31, 3): x, y, z = P[i]; ball('sp', (x*1.05, y*1.05, z+.13), (.13, .13, .1), k, 16)
    for s in (-1, 1): K.eye((.05+s*.24, -.86, 2.16), .19, (s*.05, -1, .05))
    tube('sm', [(-.2, -1.08, 1.86), (.05, -1.17, 1.77), (.3, -1.08, 1.86)], [.022]*3, mat('m', '#5a1208', .5), 10)
def chest():
    w = K.noisy(mat('w', '#a4602a', .5, .03, .3), '#7c4218', 5, .3, 14); g = mat('g', '#ffc21f', .22, 0, .6, .75); d = mat('d', '#3a1d0c', .8); box((0, 0, .5), (2, 1.2, 1), w, .07); box((0, 0, .96), (1.84, 1.04, .1), d, .02)
    for x in (-.93, .93): box((x, 0, .5), (.2, 1.28, 1.06), g, .05)
    box((0, -.62, .9), (2.06, .08, .16), g, .03); box((0, -.68, .74), (.36, .12, .42), g, .06); ball('kh', (0, -.75, .76), (.06, .03, .08), d, 16)
    n = 12; v = [(x, .62+.0-.62*C(PI*i/n)-.62*0, .62*S(PI*i/n)) for x in (-1, 1) for i in range(n+1)]; f = [(i, i+1, n+2+i, n+1+i) for i in range(n)]+[tuple(range(n+1)), tuple(range(2*n+1, n, -1))]
    lid = obj('lid', v, f, w, False); lid.location = (0, .55, 1.02); lid.rotation_euler = (1.0, 0, 0); lid.scale = (1, .72, .7)
    for x in (-.93, .93): q = obj('band', [(x+(a*.1), b, c*1.04) for a, b, c in v], f, g, False); q.location = lid.location; q.rotation_euler = lid.rotation_euler; q.scale = (1, .75, .74)
    import random; random.seed(4)
    for i in range(46): r = random.random(); a = random.random()*2*PI; x, y = .8*C(a)*r**.5, .42*S(a)*r**.5; ball('coin', (x, y-.02, 1.02+.34*(1-r)+random.random()*.05), (.19, .19, .04), g, 24, (random.uniform(-.7, .9), random.uniform(-.6, .6), 0))
    ball('gem', (.32, -.3, 1.3), (.16, .14, .17), mat('gm', '#e5285f', .08, 0, .8), 8); ball('gem', (-.42, -.28, 1.22), (.14, .12, .15), mat('gn', '#1fb6e8', .08, 0, .8), 8)
def clipboard():
    w = mat('w', '#8a5cd6', .35, .05, .5); p = mat('p', '#fffdf4', .6); s = mat('s', '#b9c0cc', .25, 0, .5, .8); t = -.14; e = bpy.data.objects.new('e', None); bpy.context.collection.objects.link(e); L = [box((0, 0, 0), (1.75, .14, 2.25), w, .1), box((0, -.1, -.08), (1.45, .05, 1.88), p, .03), box((0, -.13, 1.05), (.72, .16, .26), s, .07), box((0, -.13, 1.2), (.34, .14, .24), s, .07)]
    for x, h, c in ((-.42, .42, '#2487d8'), (0, .78, '#f0a512'), (.42, 1.14, '#2fa84f')): L.append(box((x, -.17, -.82+h/2), (.3, .12, h), mat(c, c, .35, 0, .4), .04))
    L.append(tube('tick', [(-.56, -.18, .42), (-.4, -.18, .24), (-.06, -.18, .7)], [.065, .07, .06], mat('tk', '#e5285f', .3, 0, .4), 14, 12))
    for o in L: o.parent = e
    e.location = (0, 0, 1.12); e.rotation_euler = (-.1, 0, .22)
def pad():
    b = mat('b', '#7a5be0', .3, .08, .6); k = mat('k', '#2b2150', .4, .05, .4); e = bpy.data.objects.new('e', None); bpy.context.collection.objects.link(e); L = [box((0, 0, 0), (1.7, .55, .95), b, .26)]
    for s in (-1, 1): L.append(ball('grip', (s*.84, 0, -.26), (.46, .32, .68), b, 48, (0, -s*.34, 0)))
    for z in ((.52, .17), (.17, .52)): L.append(box((-.62, -.33, .08), (z[0], .16, z[1]), k, .04))
    for x, z, c in ((.62, .3, '#ffc21f'), (.62, -.14, '#2fa84f'), (.4, .08, '#1fb6e8'), (.84, .08, '#e5285f')): L.append(ball('bt', (x, -.34, z), (.13, .1, .13), mat(c, c, .2, .05, .7), 32))
    for s in (-1, 1): L.append(ball('eye', (s*.13, -.3, .12), (.1, .05, .13), k, 24))
    L.append(tube('sm', [(-.16, -.33, -.12), (0, -.34, -.2), (.16, -.33, -.12)], [.03]*3, k, 12))
    for o in L: o.parent = e
    e.location = (0, 0, 1.05); e.rotation_euler = (-.25, -.12, .12)
ALL = [words, snake, chest, clipboard, pad]
if __name__ == '__main__':
    os.makedirs(K.OUT, exist_ok=True)
    for i in K.IDS or range(5):
        K.scene(.34); sc = bpy.context.scene; sc.render.resolution_x = sc.render.resolution_y = K.SIZE; sc.camera.data.ortho_scale = [2.5, 2.7, 3, 2.7, 2.9][i]; sc.camera.location.z += [.02, .15, .15, .12, .05][i]
        ALL[i](); sc.render.filepath = f'{K.OUT}/i{i}.png'; bpy.ops.render.render(write_still=True); print('done', i, flush=True)
