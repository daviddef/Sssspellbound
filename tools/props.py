"""Render the plants and things on the ground of the snake game, seen from above.  pip install bpy pillow
usage: python tools/props.py OUT_DIR SIZE SAMPLES [world ...]   then   python tools/props.py pack OUT_DIR
img/g0.webp has a row for each world: two big things Sssid slides under, and one small one that lies flat."""
import sys, os, math
if sys.argv[1] == 'pack':
    from PIL import Image
    s = Image.new('RGBA', (780, 2080)); [s.paste(Image.open(f'{sys.argv[2]}/{w}-{k}.png').convert('RGBA').resize((260, 260), Image.LANCZOS), (k*260, w*260)) for w in range(8) for k in range(3)]
    s.save(os.path.join(os.path.dirname(__file__), '../img/g0.webp'), quality=84, method=6); sys.exit()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, monsters as K, worlds as W
from mathutils import Vector
mat, ball, tube, rock, leaf, fern, bush, palm, noisy = K.mat, K.ball, K.tube, W.rock, W.leaf, W.fern, W.bush, W.palm, W.noisy
S, C, PI = math.sin, math.cos, math.pi
def G(*c): return [W.green(x) for x in c]
def glow(c, e=3): return mat('glow', c, .3, 0, .3, emit=e) if 'emit' in K.mat.__code__.co_varnames else shine(c, e)
def shine(c, e):
    m = mat('glow', c, .3); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = K.lin(c); b.inputs['Emission Strength'].default_value = e; return m
def ring(n, r, f): [f(C(k*2*PI/n)*r, S(k*2*PI/n)*r, k) for k in range(n)]
def crystal(x, y, h, r, lean, m):
    n = 6; v = [(x+C(j*PI/3)*r, y+S(j*PI/3)*r, -.05) for j in range(n)]+[(x+lean[0]*h+C(j*PI/3)*r*1.1, y+lean[1]*h+S(j*PI/3)*r*1.1, h*.8) for j in range(n)]+[(x+lean[0]*h*1.3, y+lean[1]*h*1.3, h*1.15)]
    K.obj('cr', v, [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)]+[(n+j, n+(j+1) % n, 2*n) for j in range(n)], m, False)
def flower(x, y, z, r, c, mid='#ffd23f'):
    p = mat('petal', c, .5, .3); ring(6, r*.7, lambda a, b, k: ball('p', (x+a, y+b, z), (r*.5, r*.5, r*.22), p, 16)); ball('m', (x, y, z+r*.12), r*.38, mat('mid', mid, .5), 16)
def shroom(x, y, z):
    ball('st', (x, y, z*.5), (z*.3, z*.3, z*.8), mat('stem', '#e6d8bd', .8, .3), 18); ball('cap', (x, y, z*1.2), (z, z, z*.62), noisy(mat('cap', '#d8352a', .35, .2, .3), '#a82219', 6, .2, 30, .02), 40)
    for k in range(9): a = k*2.4; u = .2+.6*(k % 3)/2; ball('d', (x+C(a)*z*u, y+S(a)*z*u, z*1.2+z*.6*math.sqrt(1-u*u)), (z*.13, z*.13, z*.06), mat('dot', '#fff6e6', .7), 14)

def prop(w, k):
    if w == 0:
        if k == 0: palm((0, 0, 0), .55, .02, W.trunk_mat('#8f7a62', '#5f4c3a'), G('#4f9a2c', '#3a8026', '#86b33c'), 1.25, 17)
        if k == 1: fern((0, 0, 0), 16, 1.05, G('#4f9a2c', '#6fae35')); fern((.2, .1, .1), 12, .8, G('#86b33c')); rock((.35, -.55, .05), .28, noisy(mat('r', '#b3a493', .8), '#7a6e62', 2.2, .9, 9, .12), .7, 3)
        if k == 2:
            st = noisy(mat('star', '#e8603a', .8, .1), '#ffa05a', 14, .8, 60, .03); [tube('s', [(-.15, 0, .08), (-.15+C(a)*.42, S(a)*.42, .08), (-.15+C(a)*.82, S(a)*.82, .03)], [.24, .17, .05], st, 14) for a in [j*2*PI/5+.3 for j in range(5)]]
            [ball('sh', (.75+j*.12, -.6+j*.5, .08), (.2, .16, .12), mat('shell', c, .35, .2, .3), 32) for j, c in enumerate(('#f6cfd2', '#fff0dc'))]
    if w == 1:
        if k == 0: bush((0, 0, 0), 24, 1.25, G('#3f9a34', '#2a7a2a', '#74b33c'), .24)
        if k == 1: fern((0, 0, 0), 20, 1.15, G('#3f9a34', '#5fae33')); fern((0, 0, .15), 12, .8, G('#8fc23e')); [flower(x, y, .75, .17, c) for x, y, c in ((.35, -.3, '#ff6fa8'), (-.4, -.1, '#ffb13f'), (.05, .45, '#ff6fa8'))]
        if k == 2: shroom(-.25, .1, .36); shroom(.45, -.3, .25); shroom(.3, .5, .18)
    if w == 2:
        cac = noisy(mat('cactus', '#4f8f48', .6, .1), '#74a452', 3, .3, 40, .02); th = mat('th', '#fff6d8', .5)
        def barrel(x, y, r, c):
            ball('b', (x, y, r*.7), (r*.86, r*.86, r*.8), cac, 48)
            for j in range(12):
                a = j*PI/6; P = [(x+C(a)*r*.96*S(u), y+S(a)*r*.96*S(u), r*.7+r*.88*C(u)) for u in (.25, .7, 1.2, 1.8)]; tube('rib', P, [r*.09, r*.13, r*.14, r*.1], cac, 10, 8)
                for u in (.5, .8, 1.1, 1.4): q = Vector((C(a)*S(u), S(a)*S(u), C(u))); p = Vector((x, y, r*.7))+q*r*1.02; tube('t', [p, p+q*r*.24], [.014, .003], th, 5, 1)
            flower(x, y, r*1.62, r*.3, c)
        if k == 0: barrel(-.2, .1, .72, '#ff5fa2'); barrel(.62, -.45, .4, '#ffd23f')
        if k == 1: [leaf((0, 0, 0), j*2.4, 1.2 if j % 2 else .95, .16, W.green(('#7fa65a', '#5f8f4a', '#a3bd72')[j % 3]), 1.0, .7) for j in range(26)]
        if k == 2: r = noisy(mat('r', '#b8764a', .92), '#7f4a30', 1.8, .9, 8, .12); [rock(p, q, r, .6, j) for j, (p, q) in enumerate((((-.3, .1, .05), .42), ((.4, -.25, .05), .3), ((.35, .45, .03), .18)))]; flower(-.1, -.65, .1, .16, '#ffb13f')
    if w == 3:
        snow = noisy(mat('snow', '#f6faff', .6, .35), '#dbe8f5', .6, .4, 45, .03); ice = mat('ice', '#8fdcff', .08, .5, .6)
        if k == 0:
            [leaf((0, 0, 1.3-.28*(j//11)), j*2.4+.3*(j//11), .42+.2*(j//11), .13, W.green(('#2f6f5a', '#1f5a48')[j % 2], .1), -.1, .5) for j in range(44)]; [leaf((0, 0, 1.4-.28*(j//9)), j*2.4, .3+.17*(j//9), .09, snow, -.05, .45) for j in range(36)]; ball('t', (0, 0, 1.42), .12, snow, 20)
        if k == 1: [crystal(C(j*2.4)*.32*(j > 0), S(j*2.4)*.32*(j > 0), 1.0-.08*j, .19-.01*j, (C(j*2.4)*.55*(j > 0), S(j*2.4)*.55*(j > 0)), ice) for j in range(8)]; ball('s', (0, 0, -.02), (.75, .75, .16), snow, 40)
        if k == 2: ball('b', (0, .1, .25), (.62, .62, .5), snow, 48); ball('h', (0, -.1, .75), .4, snow, 48); [ball('e', (x, -.42, .95), .06, mat('k', '#15131a', .3), 14) for x in (-.14, .14)]; tube('n', [(0, -.45, .82), (0, -.85, .72)], [.075, .01], mat('car', '#ff7a1e', .5), 14); tube('sc', [(C(a)*.4, S(a)*.4-.02, .5) for a in [j*PI/8 for j in range(17)]], [.09]*17, mat('scf', '#e02c4a', .8), 12)
    if w == 4:
        if k == 0: bush((0, 0, 0), 26, 1.05, G('#3c6a3a', '#2c5534', '#5a8a48'), .26); [flower(x, y, .85, .19, c, '#7a1230') for x, y, c in ((.3, -.35, '#e8315a'), (-.42, -.15, '#ff7fa0'), (.1, .4, '#e8315a'), (-.15, -.6, '#ff7fa0'))]
        o = noisy(mat('o', '#f07a1c', .4, .2, .3), '#d85a10', 5, .3, 20, .02)
        def pump(x, y, r): ring(9, r*.42, lambda a, b, j: ball('p', (x+a, y+b, r*.6), (r*.52, r*.52, r*.62), o, 32)); tube('st', [(x, y, r*1.05), (x+.03, y, r*1.35), (x+.12*r, y, r*1.55)], [r*.13, r*.1, r*.11], mat('g', '#5a7a34', .7), 12)
        if k == 1: pump(-.2, .15, .72); pump(.62, -.4, .42); [leaf((-.1, 0, .05), a, .95, .28, W.green('#4f7a3a'), .3, .4) for a in (2.4, 3.6, 5.0, .9)]
        if k == 2: r = noisy(mat('r', '#a39c98', .85), '#77706f', 2, .8, 10, .08); [ball('sl', p, q, r, 40) for p, q in (((-.3, .2, .02), (.5, .4, .1)), ((.45, -.3, .02), (.4, .34, .1)), ((.4, .45, .02), (.24, .2, .08)))]; [flower(x, y, .12, .12, '#c9a3ff') for x, y in ((-.5, -.5), (.05, -.55))]
    if w == 5:
        if k == 0: m = glow('#5ad8ff', 1.1); p = glow('#c06bff', 1.1); [crystal(C(j*2.4)*.35*(j > 0), S(j*2.4)*.35*(j > 0), 1.05-.07*j, .2-.01*j, (C(j*2.4)*.6*(j > 0), S(j*2.4)*.6*(j > 0)), (m, p)[j % 2]) for j in range(9)]
        if k == 1:
            t = noisy(mat('t', '#6a4fc4', .4, .3), '#3f2f94', 5, .3, 20, .02)
            for j in range(9): a = j*2.4; r = .3+.07*j; tube('al', [(0, 0, 0), (C(a)*r*.5, S(a)*r*.5, .7), (C(a)*r, S(a)*r, .95-.05*j)], [.12, .08, .06], t, 14); ball('g', (C(a)*r, S(a)*r, 1.02-.05*j), .17, glow(('#7dffb0', '#ff8fd8', '#ffe45a')[j % 3], .9), 24)
        if k == 2: r = noisy(mat('r', '#8d86b8', .9), '#5a5490', 2, .8, 10, .08); tube('cr', [(C(a)*.6, S(a)*.6, .02) for a in [j*PI/12 for j in range(26)]], [.2+.03*S(j*2) for j in range(26)], r, 14); ball('in', (0, 0, -.06), (.6, .6, .08), mat('dk', '#3a3568', .95), 40)
    if w == 6:
        r = noisy(mat('r', '#4a3a3a', .9), '#241a1c', 2, .9, 9, .14); lava = glow('#ff6a14', 2.2)
        if k == 0: [rock(p, q, r, 1.0, j) for j, (p, q) in enumerate((((0, .1, .2), .75), ((.6, -.35, .1), .4), ((-.6, -.3, .1), .36)))]; [ball('l', (x, y, z), .13, lava, 20) for x, y, z in ((.1, -.5, .75), (-.25, -.25, .95), (.62, -.6, .42), (.32, .1, 1.0))]
        if k == 1: [tube('sp', [(C(a)*.1, S(a)*.1, 0), (C(a)*.5, S(a)*.5, .55), (C(a)*.95, S(a)*.95, .75+.2*S(a*3))], [.14, .09, .015], r, 10) for a in [j*2.4 for j in range(15)]]; ball('c', (0, 0, .3), .34, lava, 32)
        if k == 2: ball('p', (0, 0, 0), (.72, .56, .06), lava, 48); ring(13, .74, lambda a, b, j: rock((a, b*.8, .03), .17+.05*S(j*3), r, .7, j))
    if w == 7:
        pot = mat('pot', '#ff8fc4', .3, .1, .5)
        if k == 0: tube('pot', [(0, 0, 0), (0, 0, .5)], [.62, .78], pot, 40, 4); ball('soil', (0, 0, .5), (.7, .7, .06), mat('so', '#3a2a22', .9), 32); bush((0, 0, .45), 22, .95, G('#2f9a6a', '#58bf7a', '#1f7a5a'), .2)
        if k == 1: o = mat('o', '#ff6a1e', .4, .1, .3); wh = mat('w', '#ffffff', .4); ball('bs', (0, 0, .05), (.72, .72, .07), o, 40); tube('c', [(0, 0, .05), (0, 0, .6), (0, 0, 1.2)], [.46, .27, .1], o, 40, 6); tube('b', [(0, 0, .42), (0, 0, .68)], [.365, .27], wh, 40, 3)
        if k == 2: ball('d', (0, 0, 0), (.72, .72, .07), noisy(mat('m', '#6d7884', .4, 0, .4), '#4d5762', 4, .4, 20, .03), 48); [tube('r', [(C(a)*q, S(a)*q, .07) for a in [j*PI/16 for j in range(33)]], [.03]*33, mat('ln', '#39424c', .5), 8) for q in (.62, .42, .22)]

if __name__ == '__main__':
    os.makedirs(K.OUT, exist_ok=True)
    for w in [int(a) for a in sys.argv[4:]] or range(8):
        for k in range(3):
            sc = K.scene(); sc.render.resolution_x = sc.render.resolution_y = K.SIZE; c = sc.camera; c.data.type = 'ORTHO'; c.data.ortho_scale = 2.75; e = math.radians(64); t = Vector((0, 0, .3)); c.location = t+Vector((0, -math.cos(e)*8, math.sin(e)*8)); c.rotation_euler = (PI/2-e, 0, 0)
            prop(w, k); sc.render.filepath = f'{K.OUT}/{w}-{k}.png'; bpy.ops.render.render(write_still=True); print('done', w, k, flush=True)
