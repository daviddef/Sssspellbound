"""Render the animals that cross the places behind the game.  pip install bpy pillow
usage: python tools/critters.py OUT_DIR SIZE SAMPLES [index ...]
Each is a loop of eight pictures, side by side in one strip (img/a0.webp and so on). They all face right."""
import bpy, math, random, sys, os
import numpy as np
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monsters as M
from monsters import lin, mat, bumpy, obj, ball, tube, lerp
OUT, SIZE, SAMPLES = M.OUT, M.SIZE, M.SAMPLES
IDS = [int(a) for a in sys.argv[4:]]
S, C, PI = math.sin, math.cos, math.pi
def noisy(m, col2, scale=6, s=.3, bs=30):
    t = m.node_tree; b = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['A'].default_value = b.inputs['Base Color'].default_value[:]; x.inputs['B'].default_value = lin(col2); r = t.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .4; r.inputs['From Max'].default_value = .6
    K = t.links.new; K(g.outputs['Object'], n.inputs['Vector']); K(n.outputs[0], r.inputs['Value']); K(r.outputs[0], x.inputs['Factor']); K(x.outputs['Result'], b.inputs['Base Color']); k = t.nodes.new('ShaderNodeTexNoise'); k.inputs['Scale'].default_value = bs; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = s; bp.inputs['Distance'].default_value = .03; K(g.outputs['Object'], k.inputs['Vector']); K(k.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal']); return m
def eye(p, r, look=(.35, -.9, .1)):
    ball('eye', p, r, mat('white', '#ffffff', .1, 0, .6), 32); d = Vector(look).normalized(); ball('pup', Vector(p)+d*r*.62, r*.56, mat('pup', '#15131a', .08, 0, .8), 24)
def plate(name, pts, m, thick=.02):
    """a thin flat shape such as a wing or a fin, from its outline"""
    n = len(pts); o = obj(name, [Vector(p) for p in pts], [tuple(range(n))], m, False); k = o.modifiers.new('s', 'SOLIDIFY'); k.thickness = thick; k.offset = 0; return o

def crab(t):
    a = t*2*PI; bob = .04*S(2*a); red = noisy(mat('c', '#e2502c', .35, .1, .4), '#c23a1e', 5, .4, 22); lo = mat('lo', '#f6b489', .5, .1)
    ball('body', (0, 0, .62+bob), (.72, .5, .4), red, 64); ball('belly', (0, -.06, .5+bob), (.6, .46, .28), lo, 48)
    for k in range(8): ball('sp', (-.45+k*.13, -.2-.1*S(k), .95+bob-.03*abs(k-3.5)), .03, lo, 12)
    for s in (-1, 1):
        tube('stalk', [(s*.2, -.32, .85+bob), (s*.24, -.36, 1.05+bob), (s*.26, -.36, 1.17+bob)], [.05, .045, .05], red, 16); eye((s*.26, -.38, 1.24+bob), .14)
        for k in range(3):
            p = a+k*2.1+(PI if s < 0 else 0); lift = max(0, S(p))*.18; x = s*(.62+.12*k); fx = s*(1.0+.14*k)+.16*C(p); y = -.28+.28*k; tube('leg', [(s*.5, y*.6, .55+bob), (x+s*.16, y-.05, .78+bob+lift*.5), (fx, y-.1, .02+lift)], [.085, .07, .025], red, 14, 8)
        w = .16*S(a+(0 if s > 0 else 1.3)); tube('arm', [(s*.55, -.3, .7+bob), (s*.95, -.45, .82+bob), (s*1.02, -.5, 1.12+bob+w)], [.1, .09, .1], red, 16)
        c = Vector((s*1.02, -.52, 1.3+bob+w)); snap = .18+.14*max(0, S(a*2)); ball('claw', c, (.22, .17, .2), red, 36)
        for q in (-1, 1): tube('nip', [c+Vector((q*.12, 0, .08)), c+Vector((q*(.16+snap*.4), 0, .28)), c+Vector((q*(.02+snap*.3), 0, .46))], [.11, .09, .02], red, 16)
    tube('mouth', [(-.16, -.5, .66+bob), (0, -.535, .59+bob), (.16, -.5, .66+bob)], [.018, .022, .018], mat('k', '#3a100a', .5), 10)
def dolphin(t):
    w = .16*S(t*2*PI); g = mat('g', '#6f8ba0', .18, .1, .7); u = mat('u', '#dfe9ee', .25, .1, .5); P = [(-1.25, 0, .55+w), (-.8, 0, .74+w*.5), (-.2, 0, .95), (.45, 0, .97), (.85, 0, .82), (1.02, 0, .74)]; tube('b', P, [.07, .19, .34, .34, .2, .1], g, 40, 14); tube('bel', [(x, -.05, z-.09) for x, _, z in P[1:5]], [.08, .27, .28, .13], u, 36, 12)
    tube('nose', [(.95, 0, .78), (1.15, 0, .69), (1.32, 0, .67)], [.12, .075, .045], g, 24); plate('fin', [(-.2, 0, 1.24), (-.42, 0, 1.6), (-.02, 0, 1.44), (.16, 0, 1.27)], g, .06); plate('fl', [(.35, -.3, .75), (.05, -.5, .38), (.2, -.36, .62)], g, .06)
    for s in (-1, 1): plate('tail', [(-1.2, 0, .56+w), (-1.62, s*.42, .5+w*1.5), (-1.48, s*.1, .53+w*1.3)], g, .06)
    eye((.74, -.2, .9), .055); tube('smile', [(.86, -.16, .76), (1.05, -.09, .68), (1.28, -.05, .67)], [.01]*3, mat('k', '#2c3f4d'), 8)
def gull(t):
    a = t*2*PI; f = S(a); wh = mat('w', '#f7f8fa', .6, .2); gr = mat('g', '#9aa5b1', .6, .1); bk = mat('b', '#33373d', .6); be = mat('be', '#f2a526', .4)
    z = .9-.1*f; tube('b', [(-.75, 0, z+.02), (-.3, 0, z), (.2, 0, z+.03), (.55, 0, z+.16)], [.04, .19, .2, .13], wh, 32); ball('h', (.62, 0, z+.2), .16, wh, 32); tube('bk', [(.75, 0, z+.18), (.95, 0, z+.13)], [.055, .01], be, 16); eye((.7, -.12, z+.26), .035); plate('tl', [(-.65, -.12, z), (-1.0, -.16, z+.02), (-1.0, .16, z+.02), (-.65, .12, z)], wh, .03)
    for s in (-1, 1):
        L = [(0, 0), (.45, .42*f+.12), (1.15, .62*S(a-.7))]; e = [Vector((.12-.12*k, s*(.1+v[0]), z+.08+v[1])) for k, v in enumerate(L)]
        for j in range(2): p, q = e[j], e[j+1]; c = (.42, .34, .06); plate('wg', [p+Vector((.12, 0, 0)), q+Vector((.12-.2*j, 0, 0)), q-Vector((c[j+1], 0, 0)), p-Vector((c[j], 0, 0))], gr if j == 0 else (gr if s else bk), .035)
        plate('tp', [e[2]+Vector((-.02, -s*.22, -.05*f)), e[2]+Vector((-.08, 0, .01)), e[2]-Vector((.12, s*.2, .02))], bk, .045)
def frog(t):
    h = max(0, S(t*PI*1.25)) if t < .8 else 0; z = .75*h; st = 1.0*h; G = noisy(mat('g', '#5fae2f', .22, .15, .6), '#3f8a20', 5, .3, 26); Y = mat('y', '#e9efb0', .4, .15, .3)
    tube('b', [(-.55, 0, .38+z), (-.1, 0, .55+z), (.35, 0, .72+z), (.62, 0, .74+z)], [.2, .37, .36, .18], G, 40); ball('bel', (.12, -.06, .5+z), (.45, .34, .27), Y, 40)
    for s in (-1, 1): ball('lid', (.42, s*.22, 1.02+z), .17, G, 28); eye((.45, s*.22-.07, 1.05+z), .14)
    for s in (-1, 1):
        y = s*.34; tube('hl', [(-.35, y, .4+z), (lerp(-.02, -.7, st), y*1.35, lerp(.42, .3, st)+z), (lerp(-.5, -1.05, st), y*1.4, lerp(.12, .12, st)+z*.9), (lerp(-.05, -1.45, st), y*1.4, .05+z*.75)], [.17, .15, .08, .07], G, 20); tube('fl', [(.3, y*.9, .45+z), (.42+.2*st, y*1.1, .25+z*1.05), (.55+.35*st, y*1.1, .05+z*1.1)], [.1, .075, .06], G, 16)
        for d in (-.12, 0, .12): ball('toe', (lerp(.02, -1.55, st), y*1.4+d, .04+z*.75), (.1, .035, .03), G, 12)
    tube('m', [(.3, -.345, .7+z), (.48, -.27, .66+z), (.62, -.17, .68+z)], [.014]*3, mat('k', '#28420f'), 8)
def butterfly(t):
    a = .25+1.05*(.5+.5*S(t*2*PI)); o = mat('o', '#f28a1e', .5, .2); d = mat('d', '#2a1a14', .5); w = mat('w', '#fff3d8', .6); z = .9-.06*S(t*2*PI); tube('b', [(-.38, 0, z-.05), (0, 0, z), (.3, 0, z+.03)], [.03, .06, .06], d, 16)
    for s in (-1, 1): 
        tube('an', [(.32, 0, z+.05), (.5, s*.08, z+.2), (.6, s*.14, z+.24)], [.012, .01, .018], d, 8); y, u = C(a)*s, S(a)
        for pts, sc in (([(.22, .02), (.62, .75), (.3, 1.0), (-.12, .72), (-.05, .05)], 1), ([(-.02, .04), (-.1, .7), (-.42, .74), (-.62, .42), (-.3, .05)], 1)):
            for m, k, off in ((d, 1.1, 0), (o, .9, -.012), (w, 0, 0)):
                if not k: continue
                cx = sum(p[0] for p in pts)/5; cy = sum(p[1] for p in pts)/5; plate('wg', [((cx+(p[0]-cx)*k), (cy+(p[1]-cy)*k)*y+off*u, z+(cy+(p[1]-cy)*k)*u-off*y) for p in pts], m, .02 if k > 1 else .05)
def tortoise(t):
    a = t*2*PI; b = .03*S(2*a); sk = noisy(mat('s', '#a8a05a', .7, .1), '#7d7a3e', 8, .5, 26); sh = noisy(bumpy(mat('sh', '#8a6433', .4, 0, .3), 3, 1), '#5e4020', 3, .2, 9); ed = mat('e', '#c79a55', .5)
    o = ball('shell', (-.12, 0, .52+b), (.82, .62, .62), sh, 64)
    for v in o.data.vertices: v.co.z = max(v.co.z, -.12)
    n = 40; tube('rim', [(-.12+.85*C(k*2*PI/n), .65*S(k*2*PI/n), .48+b) for k in range(n+1)], [.07]*(n+1), ed, 12, 2)
    for r, n in ((.0, 1), (.55, 6)):
        for k in range(n):
            q = k*2*PI/6; x, y = r*C(q), r*S(q); h = math.sqrt(max(0, 1-x*x-y*y)); pl = ball('sc', (-.12+.82*x, .62*y, .53+b+.62*h), (.23, .18, .05), ed, 20); pl.rotation_euler = (-y*1.0, x*1.0, 0)
    tube('nk', [(.55, 0, .45+b), (.85, 0, .6+b), (1.02, 0, .8+b)], [.16, .13, .14], sk); ball('hd', (1.1, 0, .87+b), (.23, .18, .17), sk, 36); eye((1.17, -.13, .95+b), .06); tube('m', [(1.12, -.17, .82+b), (1.22, -.13, .79+b), (1.31, -.05, .82+b)], [.01]*3, mat('k', '#40391a'), 8); tube('tl', [(-.9, 0, .36+b), (-1.08, 0, .3+b)], [.08, .02], sk)
    for s in (-1, 1):
        for x, f in ((.42, 0), (-.62, PI)): p = a+f+(PI if s > 0 else 0); tube('lg', [(x, s*.42, .42+b), (x+.13*C(p), s*.48, .22), (x+.2*C(p), s*.48, .04+.1*max(0, S(p)))], [.16, .14, .13], sk, 20)
def weed(t):
    m = mat('w', '#b98f55', .9); m2 = mat('w2', '#8f6a3a', .9); q = random.Random(3); e = Euler((0, t*2*PI, 0)); c = Vector((0, 0, .8+.05*abs(S(t*4*PI))))
    for k in range(90):
        d = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(); u = d.cross(Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1)))).normalized(); r = q.uniform(.45, .78); pts = [(d*C(v)+u*S(v))*r*q.uniform(.85, 1.1) for v in (0, .5, 1, 1.5, 2)]
        for p in pts: p.rotate(e)
        tube('tw', [c+p for p in pts], [.018, .016, .014, .011, .004], m if k % 3 else m2, 6, 4)
def penguin(t):
    a = t*2*PI; r = .16*S(a); bk = noisy(mat('b', '#1f2733', .45, .05, .3), '#2d3848', 8, .4, 40); wh = mat('w', '#fbfaf4', .6, .2); og = mat('o', '#f39a1d', .4, .1, .3); P = lambda x, y, z: (x+r*.0, y+S(r)*z, z+.02*abs(C(a)))
    tube('b', [P(-.05, 0, .1), P(-.02, 0, .5), P(0, 0, 1.0), P(.02, 0, 1.3)], [.36, .47, .36, .24], bk, 48); tube('w', [P(.12, -.04, .16), P(.16, -.05, .52), P(.12, -.04, .98)], [.28, .4, .24], wh, 48); ball('h', P(.04, 0, 1.45), (.3, .28, .28), bk, 48); ball('ck', P(.16, -.1, 1.42), (.2, .19, .17), wh, 32); tube('bk', [P(.3, -.04, 1.42), P(.5, -.06, 1.38)], [.08, .015], og, 20); eye(P(.22, -.23, 1.52), .055)
    n = 24; sc = mat('sc', '#e23b4e', .9); tube('sc', [P(.03+.31*C(k*2*PI/n), .3*S(k*2*PI/n), 1.2) for k in range(n+1)], [.075]*(n+1), sc, 12, 2); tube('se', [P(.12, -.32, 1.18), P(.1, -.42, .98), P(.06+.06*S(a), -.46, .78)], [.06, .07, .07], sc, 12)
    for s in (-1, 1):
        f = .22+.2*S(a*2); tube('fl', [P(-.04, s*.33, 1.05), P(-.1, s*(.5+f*.4), .8), P(-.12, s*(.52+f), .56)], [.07, .1, .03], bk, 16); q = a+(PI if s > 0 else 0); ball('ft', (.14+.17*C(q), s*.2, .05+.11*max(0, S(q))), (.24, .13, .055), og, 24)
def ghost(t):
    a = t*2*PI; m = mat('g', '#eef2ff', .35, .5, .2, emit=.35); v = []; n = 64; K = 40; z0 = .25+.08*S(a)
    for i in range(K+1):
        u = i/K; w = .6*(math.sqrt(max(0, 1-((u-.5)/.5)**2)) if u > .5 else 1+.12*(1-u*2)); z = z0+u*1.45
        for j in range(n): q = 2*PI*j/n; k = max(0, 1-u*3.2); v.append((w*C(q)*(1+.1*k*S(q*7+a))-.3*k*k-.05*S(a+u*4), w*.85*S(q)*(1+.1*k*S(q*7+a)), z+k*.13*S(q*6+a*1)))
    obj('gh', v, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(K) for j in range(n)], m); k = mat('k', '#1c1b33', .2, 0, .6)
    for s in (-1, 1): ball('e', (.2+s*.17, -.47, z0+1.02), (.085, .05, .13), k, 24); tube('ar', [(s*.5, -.2, z0+.75), (s*.75, -.3, z0+.85+.1*S(a+s)), (s*.88, -.32, z0+1.0+.14*S(a+s))], [.14, .11, .07], m)
    ball('m', (.2, -.5, z0+.78), (.11, .05, .07+.05*S(a)), k, 24); ball('c1', (-.06, -.49, z0+.86), (.08, .03, .05), mat('p', '#ff9dbd', .6), 16); ball('c2', (.46, -.39, z0+.86), (.08, .03, .05), mat('p', '#ff9dbd', .6), 16)
def bat(t):
    a = t*2*PI; f = S(a); z = .9-.1*f; b = noisy(mat('b', '#5a4668', .8, .1), '#46344f', 9, .5, 40); w = mat('w', '#7d5f8f', .55, .3); ball('b', (0, 0, z), (.26, .26, .32), b, 40); ball('h', (.05, -.06, z+.34), .24, b, 40)
    for s in (-1, 1):
        tube('er', [(.05+s*.13, -.04, z+.5), (.05+s*.2, -.04, z+.78)], [.1, .015], b, 16); eye((.07+s*.1, -.25, z+.38), .07); tube('fg', [(.05+s*.05, -.28, z+.26), (.05+s*.05, -.29, z+.18)], [.022, .004], mat('t', '#fff'+'fff', .3), 10); p = [(0, .1), (.5, .5*f+.35), (1.2, .55*S(a-.6)+.15)]; e = [Vector((s*(.2+x), 0, z+y)) for x, y in p]; plate('wg', [e[0], e[1], e[2], e[2]+Vector((-s*.18, 0, -.36)), e[1]+Vector((s*.22, 0, -.42)), e[1]+Vector((-s*.02, 0, -.68)), e[0]+Vector((s*.12, 0, -.36))], w, .03); tube('bn', e, [.045, .035, .015], b, 10)
def ufo(t):
    a = t*2*PI; z = .7+.05*S(a); mt = mat('m', '#c9d0dc', .16, 0, .4, 1); d = mat('d', '#5d6884', .3, 0, .3, .8); gl = mat('gl', '#bfeaff', .02, 0, .6); gl.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1; gl.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.05
    ball('u', (0, 0, z), (1.15, 1.15, .22), mt, 80); ball('r', (0, 0, z+.12), (.78, .78, .2), d, 64); ball('lo', (0, 0, z-.14), (.6, .6, .18), d, 64); ball('dome', (0, 0, z+.26), (.56, .56, .6), gl, 64); g = mat('g', '#7fd63f', .35, .2, .4); ball('al', (0, 0, z+.42), (.24, .22, .26), g, 40)
    for s in (-1, 1): eye((s*.1+.03, -.18, z+.48), .075); tube('at', [(s*.08, 0, z+.62), (s*.16, 0, z+.76)], [.018, .03], g, 10)
    tube('sm', [(-.06, -.225, z+.36), (.02, -.24, z+.33), (.1, -.22, z+.36)], [.012]*3, mat('k', '#1d3a10'), 8)
    for k in range(12): q = k*2*PI/12+a/12*2; on = (k+int(t*8)) % 2; ball('l', (1.0*C(q), 1.0*S(q), z-.06), .075, mat('lt', ['#ffcf3f', '#ff5fa2'][on], .3, emit=6 if on else 1.5), 16)
def dragon(t):
    """a small dragon with a flame in its mouth"""
    a = t*2*PI; f = S(a); z = 1.0-.12*f; b = bumpy(noisy(mat('b', '#c8321f', .35, .1, .4), '#8f1a14', 5, .4, 26), 16, .3); y_ = mat('y', '#ffc24a', .4, .2, .2); w = mat('w', '#ff7a2c', .45, .4); bone = mat('bn', '#ffe9c0', .3, .2, .3)
    tube('bd', [(-1.4, 0, z-.12+.12*S(a-1.6)), (-1.05, 0, z-.1+.08*S(a-1)), (-.45, 0, z), (.15, -.02, z+.02), (.6, -.04, z+.2), (.85, -.05, z+.34)], [.02, .09, .25, .27, .16, .17], b, 40, 10); tube('be', [(-.5, -.12, z-.08), (.1, -.14, z-.08), (.55, -.13, z+.1)], [.15, .19, .1], y_, 28)
    plate('tl', [(-1.35, 0, z-.1+.12*S(a-1.6)), (-1.56, 0, z+.08+.14*S(a-1.8)), (-1.7, 0, z-.12+.14*S(a-1.8)), (-1.52, 0, z-.28+.14*S(a-1.8))], w); ball('h', (.98, -.06, z+.42), (.25, .2, .19), b, 44); ball('sn', (1.2, -.07, z+.36), (.17, .14, .11), b, 36); eye((1.02, -.23, z+.49), .075, (.6, -.8, .1))
    for s in (-1, 1): tube('hn', [(.88, s*.1-.05, z+.55), (.74, s*.13-.05, z+.72), (.6, s*.14-.05, z+.78)], [.05, .035, .006], bone, 12); tube('lg', [(-.25, s*.15, z-.18), (-.35, s*.17, z-.4), (-.5, s*.17, z-.45)], [.09, .06, .03], b, 14)
    for k in range(7): x = -.95+k*.24; tube('sp', [(x, 0, z+.02+.23*S((k+1)/8*PI)), (x-.1, 0, z+.16+.23*S((k+1)/8*PI))], [.05, .006], y_, 8, 2)
    for s in (-1, 1): h = .75*f+.1; r = Vector((.12, s*.12, z+.2)); e = r+Vector((-.2, s*.25, h*.75+.2)); p = e+Vector((-.45, s*.2, h*.3-.05)); plate('wg', [r, e, p, e+Vector((-.35, 0, -.4-.1*h)), r+Vector((-.42, 0, .1)), r+Vector((-.4, 0, -.06))], w, .03); tube('bo', [r, e, p], [.05, .04, .012], b, 10)
    k = .8+.2*S(a*2); fl = mat('fl', '#ff8a1c', .5, emit=4); fi = mat('fi', '#ffe36a', .5, emit=6); tube('fi', [(1.34, -.07, z+.33), (1.5, -.07, z+.33), (1.5+.25*k, -.07, z+.36)], [.03, .085*k, .005], fl, 16); ball('f2', (1.46, -.11, z+.33), (.08, .04, .04), fi, 16)
def robot(t):
    """a delivery robot with four propellers and a parcel"""
    a = t*2*PI; z = 1.05+.05*S(a); wh = mat('m', '#eef3f8', .18, 0, .8, .1); d = mat('d', '#26303f', .25, 0, .5, .5); cy = mat('cy', '#39e6ff', .3, emit=4); pk = mat('pk', '#ff4fc3', .3, emit=3.5)
    ball('b', (0, 0, z), (.55, .42, .34), wh, 64); ball('v', (.12, -.2, z+.03), (.36, .26, .2), d, 48)
    for s in (-1, 1): ball('ey', (.16+s*.13, -.44, z+.05), (.055, .03, .05 if t not in (.5,) else .01), cy, 20)
    tube('sm', [(.08, -.445, z-.06), (.16, -.455, z-.09), (.24, -.445, z-.06)], [.012]*3, cy, 8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            e = (sx*.92, sy*.35, z+.26); tube('ar', [(sx*.4, sy*.2, z+.12), (sx*.7, sy*.3, z+.2), e], [.06, .045, .05], d, 14); ball('mo', e, (.085, .085, .1), wh, 20); ball('li', (e[0], e[1]-.02, e[2]-.12), .04, pk if sx < 0 else cy, 12); q = a*2+sx+sy; bl = mat('bl', '#9fb0c4', .3, 0, .4, .3)
            for k in (0, PI): tube('pr', [e[:2]+(z+.37,), (e[0]+C(q+k)*.2, e[1]+S(q+k)*.2, z+.38), (e[0]+C(q+k)*.38, e[1]+S(q+k)*.38, z+.37)], [.03, .045, .01], bl, 8)
    tube('an', [(0, 0, z+.3), (-.04, 0, z+.5), (-.08, 0, z+.62)], [.02, .015, .015], d, 8); ball('at', (-.08, 0, z+.65), .05, pk, 14); box = mat('bx', '#c98f4a', .8); tp = mat('tp', '#ff4fc3', .4)
    for s in (-1, 1): tube('st', [(s*.2, 0, z-.28), (s*.2, 0, z-.5)], [.015, .015], d, 8, 2)
    for m_, x0, x1, y0 in ((box, -.3, .3, .24), (tp, -.05, .05, .247)): v = [(x, y, zz) for x in (x0, x1) for y in (-y0, y0) for zz in (z-.88, z-.47+(.005 if m_ is tp else 0))]; obj('bx', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m_, False)
ALL = [crab, dolphin, gull, frog, butterfly, tortoise, weed, penguin, ghost, bat, ufo, dragon, robot]

def scene(up):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = SAMPLES; c.use_denoising = True; c.max_bounces = 5; sc.render.resolution_x = int(SIZE*1.5); sc.render.resolution_y = SIZE; sc.render.film_transparent = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .15
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.75, .88, 1, 1); b.inputs[1].default_value = .75; l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.6; l.angle = .05; l.color = (1, .94, .83); o = bpy.data.objects.new('sun', l); o.rotation_euler = Vector((.5, .7, -.75)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    k = bpy.data.cameras.new('c'); k.type = 'ORTHO'; k.ortho_scale = 3.5; o = bpy.data.objects.new('c', k); e = up; o.location = (0, -10*C(e), .98+10*S(e)); o.rotation_euler = (PI/2-e, 0, 0); sc.collection.objects.link(o); sc.camera = o
if __name__ == '__main__':
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    for i in IDS or range(len(ALL)):
        strip = None
        for f in range(8):
            scene({1: .06, 2: .35, 4: .4, 9: .02}.get(i, .2)); ALL[i](f/8); p = f'{OUT}/f{i}-{f}.png'; bpy.context.scene.render.filepath = p; bpy.ops.render.render(write_still=True); im = Image.open(p).convert('RGBA'); strip = strip or Image.new('RGBA', (im.width*8, im.height)); strip.paste(im, (im.width*f, 0))
        strip.save(f'{OUT}/a{i}.png'); print('done', i, flush=True)
