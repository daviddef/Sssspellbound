"""Render the eight places with Blender's Cycles.  pip install bpy pillow
usage: python tools/worlds.py OUT_DIR SIZE SAMPLES [index ...]
Every place is rendered by day (w0), at sunset (w0e) and at night (w0n), with a mask (w0k) that tells scene.js what moves:
red is water, green is leaves, blue is sky.
The middle of each picture stays clear, because Sssid stands there and a phone shows only the middle."""
import bpy, math, random, sys, os
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monsters as M
from monsters import lin, mat, bumpy, obj, ball, tube, lerp
OUT, SIZE, SAMPLES = M.OUT, M.SIZE, M.SAMPLES
IDS = [int(a) for a in sys.argv[4:]] or range(8)
R = random.Random(4)

def noisy(m, col2, scale=4, strength=.3, bump_scale=30, dist=.05, detail=8):
    """two mixed colours and a fine bump"""
    t = m.node_tree; b = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = b.inputs['Base Color'].default_value[:]; mx.inputs['B'].default_value = lin(col2); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .38; mr.inputs['From Max'].default_value = .62
    t.links.new(g.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs[0], mr.inputs['Value']); t.links.new(mr.outputs[0], mx.inputs['Factor']); t.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    if strength:
        k = t.nodes.new('ShaderNodeTexNoise'); k.inputs['Scale'].default_value = bump_scale; k.inputs['Detail'].default_value = 6; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
        t.links.new(g.outputs['Object'], k.inputs['Vector']); t.links.new(k.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

def land(h, m, n=220, x=46, y0=-8.4, y1=70):
    """ground from a height function; rows are closer together near the camera"""
    v = []; f = []
    for i in range(n+1):
        y = y0+(y1-y0)*(i/n)**2.2
        for j in range(n+1):
            u = (j/n-.5)*2; X = math.copysign(abs(u)**1.6, u)*x*(.25+.75*i/n); v.append((X, y, h(X, y)))
    for i in range(n):
        for j in range(n): f.append((i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j))
    return obj('land', v, f, m)

def fbm(x, y, s=1, o=3): return sum(noise.noise(Vector((x*s*2**k, y*s*2**k, 3.7)))/2**k for k in range(o))

def rock(p, r, m, sq=.7, seed=0):
    o = ball('rock', p, 1, m, 48)
    for q in o.data.vertices:
        c = q.co.normalized(); k = 1+.45*noise.noise(c*1.4+Vector((seed, 0, 0)))+.16*noise.noise(c*4+Vector((seed, 5, 0))); q.co = Vector((c.x*r*k, c.y*r*k, c.z*r*sq*k))
    return o

def leaf(p, ang, length, w, m, lift=.9, droop=1.2, n=14, cup=.25, split=0):
    """one curved leaf; split makes palm fingers"""
    d = Vector((math.cos(ang), math.sin(ang), 0)); s = Vector((-d.y, d.x, 0)); v = []; f = []; P = Vector(p); pts = []
    for i in range(n+1):
        t = i/n; pts.append(P+d*(length*t*(1-.18*t*droop))+Vector((0, 0, length*(lift*t-droop*t*t))))
    if split:
        for i in range(1, split):
            t = i/split; k = t*n; a = int(k); c = pts[a].lerp(pts[min(n, a+1)], k-a); T = (pts[min(n, a+1)]-pts[a]).normalized() if a < n else d; L = w*math.sin(math.pi*(.12+.84*t))**.7
            for q in (-1, 1):
                e = c+s*q*L*.8+T*L*.55+Vector((0, 0, -L*.38)); mid = c.lerp(e, .5)+Vector((0, 0, L*.12)); h = T*(length/split*.62); b = len(v); v += [c-h*.7, c+h*.7, mid+h*.6, mid-h*.6, e]; f += [(b, b+1, b+2, b+3), (b+3, b+2, b+4)]
        tube('rib', [pts[0], pts[n//3], pts[2*n//3], pts[n]], [.045, .035, .025, .006], m, 8, 5)
    else:
        for i in range(n+1):
            t = i/n; W = w*math.sin(math.pi*min(1, t*.92+.06))**.8*(1 if t < 1 else .02); up = Vector((0, 0, cup*W)); v += [pts[i]-s*W+up, pts[i]-s*W*.5+up*.3, pts[i], pts[i]+s*W*.5+up*.3, pts[i]+s*W+up]
        for i in range(n):
            for j in range(4): f.append((i*5+j, i*5+j+1, (i+1)*5+j+1, (i+1)*5+j))
    return obj('leaf', v, f, m)

def green(c, trans=.35):
    """a leaf lets some light through and is never one flat colour"""
    m = mat('leaf', c, .42, 0, .1); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = trans; b.inputs['Subsurface Radius'].default_value = (.1, .2, .04)
    g = t.nodes.new('ShaderNodeNewGeometry'); h = t.nodes.new('ShaderNodeHueSaturation'); r = t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .62; r.inputs['To Max'].default_value = 1.4; t.links.new(g.outputs['Random Per Island'], r.inputs['Value']); t.links.new(r.outputs[0], h.inputs['Value'])
    u = t.nodes.new('ShaderNodeMapRange'); u.inputs['To Min'].default_value = .475; u.inputs['To Max'].default_value = .52; t.links.new(g.outputs['Random Per Island'], u.inputs['Value']); t.links.new(u.outputs[0], h.inputs['Hue']); h.inputs['Color'].default_value = lin(c); t.links.new(h.outputs[0], b.inputs['Base Color']); return m

def leaves(name, P, D, L, W, m, bend=.25, seed=1):
    """thousands of small folded leaves in one mesh. P: where each starts, D: which way it points"""
    P = np.asarray(P, float); D = np.asarray(D, float); n = len(P); q = np.random.default_rng(seed); D = D/np.linalg.norm(D, axis=1, keepdims=True); L = np.broadcast_to(np.asarray(L, float), n)[:, None]; W = np.broadcast_to(np.asarray(W, float), n)[:, None]
    u = q.normal(size=(n, 3)); u[:, 2] += 1.2; S = np.cross(D, u); S /= np.linalg.norm(S, axis=1, keepdims=True)+1e-9; N = np.cross(S, D); down = np.array([0, 0, -1.])*L*bend
    mid = P+D*L*.45; tip = P+D*L+down; v = np.stack([P, mid+S*W+N*W*.35, mid-N*W*.12, mid-S*W+N*W*.35, tip], 1).reshape(-1, 3); b = np.arange(n)[:, None]*5; f = np.concatenate([b+[[0, 1, 2]], b+[[0, 2, 3]], b+[[1, 4, 2]], b+[[2, 4, 3]]]).astype(np.int32)
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def broad(x, y, z, h, spread, bark, greens, n=5200, size=.2, r=.2, seed=0):
    """a leafy tree: a trunk that forks three times, with leaves around every twig"""
    q = random.Random(seed+int(x*10)); tips = []
    def grow(p, d, l, r, k):
        e = p+d*l; m = p.lerp(e, .5)+Vector((q.uniform(-.1, .1), q.uniform(-.1, .1), 0))*l; tube('branch', [p, m, e], [r, r*.82, r*.66], bark, 10 if k else 18, 6)
        if k == 3: tips.append((e, d)); return
        for a in range(3 if k else 4):
            t = a*2*math.pi/(3 if k else 4)+q.uniform(-.5, .5); w = spread*(.75+.5*q.random()); grow(e, (d+Vector((math.cos(t)*w, math.sin(t)*w, q.uniform(0, .25)))).normalized(), l*q.uniform(.55, .75), r*.6, k+1)
    grow(Vector((x, y, z-.15)), Vector((q.uniform(-.06, .06), 0, 1)), h*.45, r, 0); P = []; D = []; G = np.random.default_rng(seed+5); each = n//len(tips)
    for e, d in tips:
        c = np.array(e); o = G.normal(size=(each, 3))*h*.075; P.append(c+o); D.append(o/h*4+np.array([0, 0, .1])+G.normal(size=(each, 3))*.5)
    P = np.concatenate(P); D = np.concatenate(D); k = G.integers(0, len(greens), len(P))
    for i, g in enumerate(greens): leaves('leaves', P[k == i], D[k == i], G.uniform(size*.7, size*1.3, (k == i).sum()), size*.27, g, .3, i)

def palm(p, h, lean, trunk, greens, size=1.7, n=21):
    x, y, z = p; pts = [Vector((x, y, z-.2)), Vector((x+lean*.18, y, z+h*.33)), Vector((x+lean*.52, y, z+h*.68)), Vector((x+lean, y, z+h))]; tube('trunk', pts, [.19, .125, .105, .1], trunk, 20, 14)
    for k in range(int(h*9)):    # the rings old fronds leave behind
        t = (k+.5)/int(h*9)*3; a = min(2, int(t)); c = pts[a].lerp(pts[a+1], t-a); w = lerp(.17, .108, k/(h*9)); ball('ringy', (c.x, c.y, c.z), (w, w, .035), trunk, 18, (0, R.uniform(-.12, .12), 0))
    P = []; D = []; top = pts[-1]; L = []
    for k in range(n):
        a = k*2.39996+R.uniform(-.2, .2); up = 1.15-1.55*k/n; l = size*R.uniform(.9, 1.15); d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0)); M = 46; line = []
        for i in range(M+1): t = i/M; line.append(top+d*(l*t*(1-.2*t*max(0, 1-up)))+Vector((0, 0, l*(up*t-1.05*t*t))))
        tube('rib', [line[0], line[M//3], line[2*M//3], line[M]], [.028, .02, .013, .004], greens[k % len(greens)], 6, 5)
        for i in range(3, M):
            T = (line[i+1]-line[i]).normalized(); w = l*.36*math.sin(math.pi*min(1, .1+.88*i/M))**.6
            for q in (-1, 1): P.append(line[i]); D.append(side*q+T*.75+Vector((0, 0, -.5-.35*R.random()))); L.append(w*R.uniform(.85, 1.1))
    P = np.array(P); D = np.array(D); L = np.array(L); k = (np.arange(len(P))//86) % len(greens)
    for i, g in enumerate(greens): leaves('leaves', P[k == i], D[k == i], L[k == i], .02, g, .35, i)
    for k in range(5): ball('nut', (top.x+.13*math.cos(k*1.3), top.y+.13*math.sin(k*1.3)-.05, top.z-.13), (.1, .1, .115), mat('nut', '#5a3a1c', .55), 20)

def fern(p, n, size, greens):
    P = []; D = []; L = []
    for k in range(n):
        a = k*2.39996; l = size*R.uniform(.7, 1.1); up = R.uniform(.7, 1.5); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); M = 30; q0 = [Vector(p)+d*(l*i/M)+Vector((0, 0, l*(up*i/M-1.25*(i/M)**2))) for i in range(M+1)]; tube('rib', [q0[0], q0[10], q0[20], q0[M]], [.012, .01, .007, .002], greens[0], 5, 4)
        for i in range(2, M):
            for q in (-1, 1): P.append(q0[i]); D.append(s*q+(q0[i+1]-q0[i]).normalized()*.45); L.append(l*.26*(1-i/M)**.75+.015)
    leaves('leaves', P, D, L, np.array(L)*.16, greens[R.randrange(len(greens))], .2)

def bush(p, n, size, greens, w=.2):
    for k in range(n): leaf(p, k*2.4+R.random(), size*R.uniform(.7, 1.1), size*w, greens[k % len(greens)], R.uniform(.9, 1.7), R.uniform(.5, 1.25))

def grass(o, count, length, cols, m_slot_mat, where=None):
    o.data.materials.append(m_slot_mat); vg = o.vertex_groups.new(name='d')
    for q in o.data.vertices: vg.add([q.index], where(q.co) if where else 1, 'REPLACE')
    bpy.context.view_layer.objects.active = o; ps = o.modifiers.new('g', 'PARTICLE_SYSTEM').particle_system; s = ps.settings; s.type = 'HAIR'; s.count = count; s.hair_length = length; s.hair_step = 3; s.child_type = 'INTERPOLATED'; s.rendered_child_count = 9; s.child_percent = 1; s.child_length = 1
    s.use_advanced_hair = True; s.normal_factor = .01; s.factor_random = .012; s.roughness_2 = .06; s.roughness_endpoint = .05; s.root_radius = 1; s.tip_radius = .1; s.radius_scale = .012; s.material = len(o.data.materials); ps.vertex_group_density = 'd'; return ps

def blade_mat(a, b):
    m = mat('blade', a, .5); t = m.node_tree; h = t.nodes.new('ShaderNodeHairInfo'); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['A'].default_value = lin(a); x.inputs['B'].default_value = lin(b); t.links.new(h.outputs['Intercept'], x.inputs['Factor']); t.links.new(x.outputs['Result'], t.nodes['Principled BSDF'].inputs['Base Color']); return m

TIME = {    # top, middle and bottom of the sky, cloud, sun colour, sun strength, light from the sky, sun direction
 'day': None, 'dusk': ('#3f4f92', '#f0835c', '#ffd08a', '#ff9f7d', (1, .6, .34), 2.6, .62, (.78, -.1, -.22)), 'night': ('#050a22', '#0e1c46', '#29437c', '#31456f', (.5, .68, 1), 1.7, 1.9, (.45, .55, -.7))}

def sky(t, day):
    """a real-looking sky: a gradient, drifting cloud made of noise, and at night stars and a moon"""
    sc = bpy.context.scene; w = sc.world; T = w.node_tree; T.nodes.clear(); N = T.nodes.new; K = T.links.new
    top, mid, low, cl, sun, power, fill, way = TIME[t] or (day['top'], day['mid'], day['low'], day.get('cloud', '#ffffff'), day['sun'], day['power'], day['fill'], day['way'])
    if t != 'day' and 'space' in day: top, mid, low, cl = {'dusk': ('#2b1c5e', '#8a3f9a', '#ff9fb0', '#c777c9'), 'night': ('#04031a', '#160f45', '#3b2a7c', '#5a3f9e')}[t]
    out = N('ShaderNodeOutputWorld'); bg = N('ShaderNodeBackground'); K(bg.outputs[0], out.inputs[0]); tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'], sp.inputs[0])
    rp = N('ShaderNodeValToRGB'); K(sp.outputs['Z'], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = lin(low); e[1].position = .55; e[1].color = lin(top); q = e.new(.16); q.color = lin(mid)
    def m(op, a, b): x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = False; [K(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return x.outputs[0]
    h = m('ADD', m('MAXIMUM', sp.outputs['Z'], 0.), .1); cv = N('ShaderNodeCombineXYZ'); K(m('DIVIDE', sp.outputs['X'], h), cv.inputs[0]); K(m('DIVIDE', sp.outputs['Y'], h), cv.inputs[1]); cv.inputs[2].default_value = day.get('seed', 1)
    def noise_(sc_, off, det=10): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = .56; mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = off; mp.inputs['Scale'].default_value = (.8, 1.25, 1); K(cv.outputs[0], mp.inputs[0]); K(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def rng(v, a, b, c=0., d=1.): r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; K(v, r.inputs['Value']); [setattr(r.inputs[k], 'default_value', x) for k, x in (('From Min', a), ('From Max', b), ('To Min', c), ('To Max', d))]; return r.outputs[0]
    n1 = noise_(.62, (3.1, 1.7, 0)); amount = m('MULTIPLY', rng(n1, day.get('clear', .52), day.get('clear', .52)+.17), rng(sp.outputs['Z'], .015, .12)); light = rng(noise_(.62, (3.16, 1.62, 0)), .5, .78, 1., .72)
    def mix_(f, a, b): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; [K(v, x.inputs[k]) if hasattr(v, 'links') else setattr(x.inputs[k], 'default_value', v) for k, v in (('Factor', f), ('A', a), ('B', b))]; return x.outputs['Result']
    c = mix_(light, lin(top), lin(cl)); base_ = rp.outputs[0]
    if t == 'night' or 'space' in day:
        vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 95; K(tc.outputs['Generated'], vo.inputs['Vector']); st = m('MULTIPLY', rng(vo.outputs['Distance'], .06, .16, 1., 0.), rng(vo.outputs['Color'], .45, .9, .05, 1.)); base_ = mix_(m('MULTIPLY', st, .9 if t == 'night' else .55), base_, (1.6, 1.6, 1.45, 1))
    if t == 'night' and day.get('aurora'):
        wv = N('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 3.4; wv.inputs['Detail'].default_value = 5; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, .4, .22); K(tc.outputs['Generated'], mp.inputs[0]); K(mp.outputs[0], wv.inputs['Vector']); band = m('MULTIPLY', rng(wv.outputs[0], .47, .66), m('MULTIPLY', rng(sp.outputs['Z'], .1, .22), rng(sp.outputs['Z'], .24, .6, 1., 0.))); base_ = mix_(m('MULTIPLY', band, .8), base_, lin('#4dffb8')); amount = m('MULTIPLY', amount, .15)
    if t == 'night' and 'space' not in day:    # the moon
        d = N('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; K(tc.outputs['Generated'], d.inputs[0]); mo = Vector(day.get('moon', (-.16, .9, .3))).normalized(); d.inputs[1].default_value = mo; face = noise_(5, (0, 0, 0), 4); base_ = mix_(rng(d.outputs['Value'], .02, .16, .3, 0.), base_, lin('#9fb8ff')); base_ = mix_(rng(d.outputs['Value'], .038, .041, 1., 0.), base_, (1.5, 1.45, 1.25, 1))
    K(mix_(m('MULTIPLY', amount, day.get('thick', .92)), base_, c), bg.inputs[0]); lp = N('ShaderNodeLightPath'); K(mix_(lp.outputs['Is Camera Ray'], (fill,)*3+(1,), (1, 1, 1, 1)), bg.inputs[1])
    l = bpy.data.objects['sun']; l.data.energy = power; l.data.color = sun; l.data.angle = .02 if t != 'night' else .05; l.rotation_euler = Vector(way).to_track_quat('-Z', 'Y').to_euler()
    for g in bpy.data.materials:    # windows and lamps are brighter after dark
        if g.name.startswith('glow'): g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = {'day': .7, 'dusk': 2.6, 'night': 5}[t]
    for q in bpy.data.lights:
        if q.type == 'POINT': q.energy = {'day': 0, 'dusk': 26, 'night': 44}[t]

DAY = {}
def base(top, low, sun_dir, sun_pow=3.4, sun_col=(1, .93, .8), fill=.9, mid=None, **more):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    sc.render.resolution_x = sc.render.resolution_y = SIZE; sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    l = bpy.data.lights.new('sun', 'SUN'); o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); cam.lens = 34; o = bpy.data.objects.new('c', cam); o.location = (0, -9, 2.7); o.rotation_euler = (math.radians(84), 0, 0); sc.collection.objects.link(o); sc.camera = o
    DAY.clear(); DAY.update(top=top, low=low, mid=mid or low, way=sun_dir, power=sun_pow, sun=sun_col, fill=fill, **more); sky('day', DAY); return sc

def ocean(depth, deep, shallow, foam=True, z=-.1, x=46, y0=.8, y1=130, wave=.06, sharp=1.):
    """water: waves in the mesh, small ripples in the bump, colour by depth and broken foam where it meets the land.
    depth(x, y) is how far out from the edge a place is"""
    v = []; f = []; n = 420; D = []
    for i in range(n+1):
        y = y0+(y1-y0)*(i/n)**2.6
        for j in range(n+1):
            X = math.copysign(abs((j/n-.5)*2)**1.35, j-n/2)*x*(.25+1.3*i/n); d = depth(X, y); far = min(1, max(0, d)/5)
            h = noise.noise(Vector((X*.32, y*1.05, 1)))+.5*noise.noise(Vector((X*.8+y*.2, y*2.1, 5)))+.22*noise.noise(Vector((X*2.1, y*4.3, 9))); v.append((X, y, z+wave*h*far)); D.append(d)
    f = [(i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j) for i in range(n) for j in range(n)]
    m = mat('sea', deep, .045, 0); o = obj('sea', v, f, m); c = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', c); at = o.data.attributes.new('d', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.array([depth(a, b) for a, b, _ in c.reshape(-1, 3)], np.float32))
    t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['IOR'].default_value = 1.33; N = t.nodes.new; K = t.links.new; a = N('ShaderNodeAttribute'); a.attribute_name = 'd'; ge = N('ShaderNodeNewGeometry')
    def rng(v_, a_, b_, c=0., d=1.): r_ = N('ShaderNodeMapRange'); r_.interpolation_type = 'SMOOTHSTEP'; K(v_, r_.inputs['Value']); [setattr(r_.inputs[k], 'default_value', q) for k, q in (('From Min', a_), ('From Max', b_), ('To Min', c), ('To Max', d))]; return r_.outputs[0]
    def nz(sc, st=(1, 1, 1), det=8): q = N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = det; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; K(ge.outputs['Position'], mp.inputs[0]); K(mp.outputs[0], q.inputs['Vector']); return q.outputs[0]
    def ma(op, p_, q_): k = N('ShaderNodeMath'); k.operation = op; [K(e, k.inputs[i]) if hasattr(e, 'links') else setattr(k.inputs[i], 'default_value', e) for i, e in enumerate((p_, q_))]; return k.outputs[0]
    d = ma('ADD', a.outputs['Fac'], ma('MULTIPLY', ma('SUBTRACT', nz(.9), .5), 1.1))
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K(rng(d, .1, 9), mx.inputs['Factor']); mx.inputs['A'].default_value = lin(shallow); mx.inputs['B'].default_value = lin(deep); col = mx.outputs['Result']
    if foam:
        e = a.outputs['Fac']; w = ma('MULTIPLY', ma('SUBTRACT', nz(1.3, det=3), .5), .9); e = ma('ADD', e, w); lace = nz(5.5, (1, 1.6, 1), 10); line = lambda at_, wd: ma('MAXIMUM', ma('SUBTRACT', 1., ma('DIVIDE', ma('ABSOLUTE', ma('SUBTRACT', e, at_), 0.), wd)), 0.)
        fo = ma('MAXIMUM', line(.08, .2), ma('MAXIMUM', ma('MULTIPLY', line(.75, .45), .72), ma('MULTIPLY', line(1.9, .5), .5))); fo = rng(ma('ADD', fo, ma('MULTIPLY', ma('SUBTRACT', lace, .5), 2.1)), .42, .66)
        fx = N('ShaderNodeMix'); fx.data_type = 'RGBA'; K(fo, fx.inputs['Factor']); K(col, fx.inputs['A']); fx.inputs['B'].default_value = (.92, .96, .97, 1); col = fx.outputs['Result']; K(rng(fo, 0, 1, .045, .7), b.inputs['Roughness'])
    K(col, b.inputs['Base Color']); K(rng(a.outputs['Fac'], -.05, .5, .15, 1.), b.inputs['Alpha'])
    bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = .05*sharp; bp.inputs['Strength'].default_value = .55; K(ma('ADD', nz(3.2, (1, 2.4, 1), 6), ma('MULTIPLY', nz(11, (1, 2, 1), 4), .4)), bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal']); return o

def ground(m, wet=None):
    """small stones and grain so the ground is not one smooth colour; wet(x, y) darkens it by the water"""
    t = m.node_tree; b = t.nodes['Principled BSDF']; N = t.nodes.new; K = t.links.new; b.inputs['Specular IOR Level'].default_value = .2; l = b.inputs['Base Color'].links[0].from_socket; g = N('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 70; g.inputs['Detail'].default_value = 3; r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = .82; r.inputs['To Max'].default_value = 1.12
    tc = N('ShaderNodeTexCoord'); K(tc.outputs['Object'], g.inputs['Vector']); K(g.outputs[0], r.inputs['Value']); h = N('ShaderNodeHueSaturation'); K(r.outputs[0], h.inputs['Value']); K(l, h.inputs['Color']); K(h.outputs[0], b.inputs['Base Color'])
    if wet:
        a = N('ShaderNodeAttribute'); a.attribute_name = 'wet'; x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; K(a.outputs['Fac'], x.inputs['Factor']); K(h.outputs[0], x.inputs['A']); x.inputs['B'].default_value = (.42, .36, .3, 1); K(x.outputs['Result'], b.inputs['Base Color']); q = N('ShaderNodeMapRange'); K(a.outputs['Fac'], q.inputs['Value']); q.inputs['To Min'].default_value = .9; q.inputs['To Max'].default_value = .22; K(q.outputs[0], b.inputs['Roughness'])
    return m

def setwet(o, f):
    c = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); a = o.data.attributes.new('wet', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.array([f(x, y) for x, y, _ in c], np.float32))

def trunk_mat(a, b):
    m = noisy(mat('trunk', a, .88), b, 3, .8, 9, .06); return m

def island(x, y, r, h, greens, soil, seed):
    """a far island: a hill with a coat of leaves"""
    q = np.random.default_rng(seed); hh = lambda a, b: h*max(0, 1-((a/r)**2+(b/(r*.6))**2))**.7*(1+.5*noise.noise(Vector((a*.35+seed, b*.35, 1))))
    v = []; n = 50
    for i in range(n+1):
        for j in range(n+1): a = (j/n*2-1)*r*1.02; b = (i/n*2-1)*r*.62; v.append((x+a, y+b, hh(a, b)-.35))
    obj('isl', v, [(i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j) for i in range(n) for j in range(n)], soil); P = []
    while len(P) < 16000:
        a = q.uniform(-r, r); b = q.uniform(-r*.6, r*.6); z = hh(a, b)
        if z > .3: P.append((x+a, y+b, z-.35+abs(noise.noise(Vector((a*1.6, b*1.6, seed))))*1.3*q.random()))
    D = q.normal(size=(len(P), 3)); D[:, 2] += .5; P = np.array(P); k = q.integers(0, len(greens), len(P))
    for i, g in enumerate(greens): leaves('far', P[k == i], D[k == i], .55, .17, g, .3, i)

def beach():
    base('#1f78d4', '#d3ecfa', (.62, .55, -.62), 4.4, mid='#7cc3f0', seed=2.3, clear=.5)
    shore = lambda x: 2.7+.5*math.sin(x*.45)+.2*math.sin(x*1.3+1)
    sand = ground(noisy(mat('sand', '#e9cb93', .92), '#d4ac6c', 1.6, .5, 26, .05), 1)
    o = land(lambda x, y: .028*math.sin(y*5+fbm(x, y, .4)*6+x*.6)*(1 if y < 2 else 0)+.13*fbm(x, y, .35)-max(0, y-shore(x)+.6)*.16, sand, 300); setwet(o, lambda x, y: min(1, max(0, (y-shore(x)+.85+.25*fbm(x, y, 1.1))/.5)))
    ocean(lambda x, y: y-shore(x)-.05+.25*noise.noise(Vector((x*1.4, 0, 0))), '#0a4f82', '#3fc4c0')
    tr = trunk_mat('#8f7a62', '#5f4c3a'); G = [green('#4f8a2c'), green('#356f22'), green('#7fa53a')]
    palm((-3.0, 1.2, 0), 3.9, 1.0, tr, G); palm((-4.7, 2.2, 0), 3.2, -.6, tr, G, 1.55); palm((3.6, 1.8, 0), 3.5, -.8, tr, G); palm((5.7, .4, 0), 2.9, .5, tr, G, 1.55)
    st = noisy(mat('rock', '#9b8d7c', .8), '#5f564c', 2.2, .9, 9, .12)
    for i, (x, y, r) in enumerate([(-2.5, 1.9, .42), (-3.3, .7, .3), (2.9, 1.2, .38), (3.5, .5, .25), (2.2, 2.4, .2), (-2.05, 2.5, .22)]): rock((x, y, .05), r, st, .7, i)
    fern((-3.7, 1.0, 0), 12, .75, G); fern((4.3, 1.5, 0), 12, .8, G); fern((-5.4, 1.2, 0), 12, .9, G); fern((6.4, 1.6, 0), 12, .9, G)
    soil = mat('isl', '#5d5a3a', .95); g2 = [green('#3f6f34', .1), green('#57853c', .1), green('#2f5b32', .1)]; island(-8, 46, 6.5, 3.4, g2, soil, 7); island(10, 60, 8.5, 4.2, g2, soil, 3)
    star = noisy(mat('star', '#d9603a', .8, .1), '#f08a4a', 14, .8, 60, .03)
    for (x, y, r) in [(-1.7, -3.3, .2), (2.1, -4.4, .16)]:
        for k in range(5): a = k*2*math.pi/5+.3; tube('st', [(x, y, .05), (x+math.cos(a)*r*.6, y+math.sin(a)*r*.6, .06), (x+math.cos(a)*r*1.2, y+math.sin(a)*r*1.2, .02)], [r*.33, r*.24, r*.07], star, 12)
    sh = mat('shell', '#f0cfc4', .35, .2, .3)
    for (x, y, r) in [(1.5, -2.6, .13), (-2.3, -4.8, .1), (.9, -5.2, .08)]: ball('shell', (x, y, .05), (r, r*.8, r*.5), sh, 32)

def pool(cx, cy, rx, ry):
    """how far inside a pond a place is: 1 in the middle, 0 at the edge, less than 0 outside"""
    return lambda x, y: 1-math.hypot((x-cx-.25*math.sin(y*1.3))/rx, (y-cy)/ry)+.12*noise.noise(Vector((x*.9, y*.9, 2)))

def jungle():
    base('#4c9fd0', '#eaf4d2', (.5, .62, -.66), 4.4, (1, .93, .74), .8, mid='#b7dfd6', seed=4)
    P = pool(.1, 4.6, 2.5, 3.0); soil = ground(noisy(mat('moss', '#5d7a34', .95), '#4b4a26', 1.2, .8, 14, .08))
    o = land(lambda x, y: .12*fbm(x, y, .4)+max(0, abs(x)-2.6)*.12-.75*max(0, min(1, P(x, y)*2.4+.2)), soil, 300)
    ocean(lambda x, y: P(x, y)*4.2, '#0e4a3c', '#3f8f6c', False, -.27, 7, .8, 9, .02, .5)
    grass(o, 22000, .22, None, blade_mat('#2c5c1c', '#8fb443'), lambda c: 0 if c.y > 9 or P(c.x, c.y) > -.12 else (.3 if abs(c.x) < 1.6 and c.y < 1 else 1))
    G = [green('#3f8a34'), green('#2a6b2a'), green('#5f9c33'), green('#86ad3c')]; bark = trunk_mat('#6f5a42', '#4c5a30')
    for x, y, h, sp, sd in [(-3.9, 3.6, 5.2, .7, 1), (4.2, 4.0, 5.6, .7, 2), (-6.8, 7, 7.5, .7, 3), (7.2, 7.5, 7.5, .7, 4), (-3.4, 11.5, 7, .75, 5), (3.6, 13, 7.6, .75, 6)]: broad(x, y, 0, h, sp, bark, G, 26000, .22, .3 if h < 6 else .42, sd)
    for x, y, h, l in [(-2.7, 8.3, 3.8, .6), (2.9, 8.8, 4.2, -.7)]: palm((x, y, 0), h, l, bark, G, 1.7)
    for x, y, n, z in [(-2.6, 1.4, 18, 1.15), (-4.2, .9, 20, 1.4), (2.9, 1.5, 18, 1.15), (4.5, .8, 20, 1.45), (-3.3, 5.4, 18, 1.3), (3.4, 5.9, 18, 1.35), (-1.9, 8, 14, 1.1), (1.9, 8.4, 14, 1.1), (-5.7, 2.8, 18, 1.5), (6.1, 3, 18, 1.5)]: fern((x, y, .02), n, z, G)
    dark = mat('isl', '#2f4422', .95); far = [green('#5e8f49', .1), green('#477a3f', .1), green('#76a357', .1)]
    for k, (x, y, w, h) in enumerate([(-15, 27, 10, 9), (0, 33, 13, 8), (15, 28, 10, 9.5)]): island(x, y, w, h, far, dark, k+11)
    st = noisy(mat('rock', '#7d8071', .85), '#4a5a34', 2, .9, 9, .12)
    for i, (x, y, q) in enumerate([(-1.9, 2.4, .32), (-2.4, 3.2, .42), (2.3, 2.7, .4), (1.8, 2.0, .22), (2.6, 4.6, .5), (-2.5, 6, .5), (.8, 7.6, .4)]): rock((x, y, -.1), q, st, .7, i+20)
    vine = mat('vine', '#56702c', .8)
    for x0, x1, y, z, d in [(-3.8, 4.1, 3.7, 5.4, 1.1), (1.4, 6, 6, 6.2, 1.2)]: tube('vine', [(x0, y, z), (lerp(x0, x1, .25), y, z-d*.75), (lerp(x0, x1, .5), y, z-d), (lerp(x0, x1, .75), y, z-d*.75), (x1, y, z)], [.04]*5, vine, 10)
    cap = noisy(mat('cap', '#c8352a', .4, .2, .3), '#9c2219', 6, .2, 30, .02); stem = mat('stem', '#e6d8bd', .8, .3); dot = mat('dot', '#f4eee0', .7)
    for x, y, z in [(-1.75, .3, .26), (-2.1, -.1, .17), (2.0, .3, .24), (2.4, 0, .16)]:
        tube('stem', [(x, y, -.05), (x, y, z*.8), (x, y, z*1.4)], [z*.32, z*.25, z*.28], stem, 18); c = ball('cap', (x, y, z*1.35), (z, z, z*.7), cap, 40)
        for q in c.data.vertices: q.co.z = max(q.co.z, -.12)
        for k in range(9): a = k*.9; u = .35+.35*(k % 2); ball('dot', (x+math.cos(a)*z*u, y+math.sin(a)*z*u, z*1.35+z*.68*math.sqrt(1-u*u)), (z*.11, z*.11, z*.05), dot, 14)

def desert():
    base('#2a7fcf', '#f6e3bd', (.7, .6, -.6), 4.6, (1, .9, .74), .8, '#a9d6ec', seed=6, clear=.56)
    sand = ground(noisy(mat('sand', '#dca763', .95), '#c67f42', .7, .35, 40, .03)); P = pool(.9, 7.2, 2.9, 1.9)
    dune = lambda x, y: .06*math.sin(y*3.2+x*.5+fbm(x, y, .3)*3)*(1 if y < 8 else 1.5)*.5+(0 if y < 3 else (y-3)*.03)+max(0, min(1, (y-5)/9))*1.1*(math.sin(x*.28+y*.13)+fbm(x, y, .09))+max(0, abs(x)-3)*.05-.8*max(0, min(1, P(x, y)*2.4+.25))
    land(dune, sand, 300); ocean(lambda x, y: P(x, y)*4, '#0d5a68', '#58b8a8', False, -.12, 6, 4, 10.5, .015, .4)
    G = [green('#5b8a34'), green('#3f6f28'), green('#86a544')]; tr = trunk_mat('#8f7550', '#634c33')
    for x, y, h, l in [(-1.9, 8.2, 2.9, .5), (3.7, 8.6, 3.3, -.6), (3.1, 9.4, 2.5, .5), (-2.6, 9, 2.2, -.5)]: palm((x, y, dune(x, y)), h, l, tr, G, 1.35)
    for x, y in [(-1.6, 6.3), (3.3, 6.4), (-2.1, 7.4), (3.9, 7.4)]: fern((x, y, dune(x, y)), 14, .7, G)
    py = bumpy(noisy(mat('stone', '#d3ab6c', .95), '#a87a45', 1, .6, 6, .15), 3, .3)
    for x, y, s in [(-6.5, 26, 6.5), (6.8, 33, 8.5), (.8, 46, 7)]:
        n = 14
        for k in range(n):
            a = s*(1-k/n); z = k/n*s*1.05-.6; h = s*1.05/n; v = [(x+sx*a*.72, y+sy*a*.72, z+dz*h) for dz in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; obj('step', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], py, False)
    cac = noisy(mat('cactus', '#4d7d45', .65, .1), '#6b8f4a', 3, .3, 40, .02); fl = mat('flower', '#ff5fa2', .4, .3); thorn = mat('thorn', '#fff6d8', .5)
    def stalk(pts, r):
        o = tube('cactus', pts, r, cac, 60, 14); me = o.data; n = 60
        return o
    def cactus(x, y, s):
        z = dune(x, y); rib = []
        for pts, r in [([(x, y, z-.1), (x, y, z+.9*s), (x, y, z+1.9*s), (x, y, z+2.35*s)], .27*s), ([(x-.15*s, y, z+.8*s), (x-.62*s, y, z+.85*s), (x-.72*s, y, z+1.25*s), (x-.72*s, y, z+1.6*s)], .17*s), ([(x+.15*s, y, z+1.1*s), (x+.58*s, y, z+1.15*s), (x+.66*s, y, z+1.5*s), (x+.66*s, y, z+1.95*s)], .16*s)]:
            stalk(pts, [r, r, r, r*.75]); e = pts[-1]; ball('top', e, (r*.76, r*.76, r*.7), cac, 40); ball('fl', (e[0], e[1]-.02, e[2]+r*.68), r*.36, fl, 20)
            for k in range(7):    # ribs
                a = -math.pi*(k+.5)/7; tube('rib', [(p[0]+math.cos(a)*r*.93*(1 if i < 3 else .78), p[1]+math.sin(a)*r*.93*(1 if i < 3 else .78), p[2]) for i, p in enumerate(pts)], [r*.16]*4, cac, 8, 8)
            for k in range(40): i = R.randrange(3); q = Vector(pts[i]).lerp(Vector(pts[i+1]), R.random()); a = -R.random()*math.pi; tube('th', [q+Vector((math.cos(a)*r, math.sin(a)*r, 0)), q+Vector((math.cos(a)*r*1.35, math.sin(a)*r*1.35, .01))], [.008, .002], thorn, 5, 1)
    cactus(-2.9, 1.3, 1.25); cactus(3.2, 2.2, 1.1); cactus(-5.2, 3.6, 1.2); cactus(5.6, 1.4, 1.3)
    st = noisy(mat('rock', '#a8683f', .92), '#6f4029', 1.8, .9, 8, .12)
    for i, (x, y, r) in enumerate([(-2.1, 1.9, .35), (-3.8, .4, .42), (2.4, 1.0, .3), (4.2, .5, .5), (-7, 9, 1.6), (7.5, 11, 2)]): rock((x, y, dune(x, y)), r, st, .75, i+11)

def frost():
    base('#2f7fc8', '#e4f1fa', (.6, .62, -.5), 3.3, (1, .94, .85), .8, '#a5cfec', seed=8, aurora=True); P = pool(1.0, 6.3, 3.0, 2.7)
    snow = noisy(mat('snow', '#f3f7fb', .65, .35), '#dbe8f5', .6, .5, 45, .03); hill = lambda x, y: .16*fbm(x, y, .3)+max(0, abs(x)-2.8)*.14+max(0, y-14)*.02-.8*max(0, min(1, P(x, y)*2.4+.25)); land(hill, snow, 300); ocean(lambda x, y: P(x, y)*4.5, '#0b3a5c', '#4f9dba', False, -.2, 6, 3, 9.6, .012, .3)
    mt = noisy(mat('mount', '#6d7f94', .9), '#46566b', .5, 1, 1.4, .7); cap = mat('capsnow', '#ffffff', .6, .4)
    for x, y, r, h in [(-9, 44, 9, 12), (3, 54, 11, 15), (13, 46, 9, 11), (-2, 62, 10, 11)]:
        for m, lo in ((mt, 0), (cap, .52)):
            v = []; f = []; n = 72; K = 40
            for k in range(K+1):
                t = lerp(lo, 1, k/K)
                for j in range(n): a = 2*math.pi*j/n; q = Vector((math.cos(a), math.sin(a), t*2)); rr = r*(1-t)**.9*(1+.3*noise.noise(q*1.6+Vector((x, 0, 0)))+.12*noise.noise(q*5))+(.12 if lo else 0); zz = t*h+(0 if not lo else (.9*noise.noise(q*3) if k == 0 else .1)); v.append((x+math.cos(a)*rr, y+math.sin(a)*rr, zz-.5))
            for k in range(K):
                for j in range(n): f.append((k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j))
            obj('mt', v, f, m)
    G = [green('#2f5f4a', .1), green('#1f4a3a', .1), green('#3d6f50', .1)]; white = mat('snowleaf', '#f2f7fc', .6, .3); bark = trunk_mat('#5f4a3a', '#3f3128')
    def tree(x, y, s):
        """a fir: rings of drooping branches, each with needles, and snow lying on top"""
        z = hill(x, y); H = 3.1*s; q = np.random.default_rng(int(abs(x*31+y*7))); tube('tk', [(x, y, z-.1), (x, y, z+H*.5), (x, y, z+H)], [.13*s, .08*s, .012], bark); P_ = []; D = []; L = []; SP = []; SD = []
        for k in range(120):
            t = (k/120)**.85; a = k*2.39996+q.uniform(-.3, .3); l = 1.12*s*(1-t)**.85*q.uniform(.82, 1.12)+.05; h = z+.32*s+t*(H-.36*s); d = np.array([math.cos(a), math.sin(a), 0]); sd = np.array([-d[1], d[0], 0]); M_ = int(10+34*l)
            for i in range(M_):
                u = (i+.5)/M_; c = np.array([x, y, h])+d*l*u+np.array([0, 0, l*(.10*u-.42*u*u)])
                for w in (-1, 1): P_.append(c); D.append(d*.8+sd*w*q.uniform(.5, 1.1)+np.array([0, 0, q.uniform(-.35, .2)])); L.append(.2*s*(1-.45*u)*q.uniform(.8, 1.2))
                if u > .25 and q.random() < .75: SP.append(c+np.array([0, 0, .025*s])); SD.append(d+sd*q.uniform(-1, 1))
        P_ = np.array(P_); D = np.array(D); L = np.array(L); k = q.integers(0, 3, len(P_))
        for i, g in enumerate(G): leaves('needles', P_[k == i], D[k == i], L[k == i], .016*s, g, .3, i)
        leaves('snowleaf', SP, SD, .13*s, .035*s, white, .15, 5)
    for x, y, s in [(-3.0, 1.9, 1.05), (-4.6, 3.6, 1.35), (3.3, 2.4, 1.1), (5.0, 3.6, 1.4), (-6.8, 7, 1.7), (7.4, 8, 1.8), (-2.6, 13, 1.5), (3, 15, 1.7), (1.2, 21, 1.8), (-5.4, 18, 1.8)]: tree(x, y, s)
    ice = mat('ice', '#bfeaff', .04, 0, .5); b = ice.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = .75; b.inputs['IOR'].default_value = 1.25
    for x, y, s, l in [(-2.1, 1.2, .8, -.2), (-1.85, 1.4, .5, .15), (-2.4, 1.5, .55, -.35), (2.3, .9, .7, .2), (2.65, 1.1, 1.0, .1), (2.05, 1.2, .45, -.15)]:
        v = [(x+math.cos(j*math.pi/3)*.17*s, y+math.sin(j*math.pi/3)*.17*s, -.1) for j in range(6)]+[(x+l+math.cos(j*math.pi/3)*.2*s, y+math.sin(j*math.pi/3)*.2*s, .95*s) for j in range(6)]+[(x+l*1.25, y, 1.35*s)]; obj('ice', v, [(j, (j+1) % 6, 6+(j+1) % 6, 6+j) for j in range(6)]+[(6+j, 6+(j+1) % 6, 12) for j in range(6)], ice, False)
    X, Y = -1.3, 8.5; Z = hill(X, Y); ig = mat('ig', '#eef8ff', .55, .4); line = mat('ln', '#b9dcf2', .7)
    ball('dome', (X, Y, Z), 1.6, ig, 72); tube('porch', [(X+.25, Y-1.1, Z), (X+.32, Y-2.1, Z)], [.72, .72], ig, 40, 2); ball('door', (X+.33, Y-2.1, Z), (.5, .06, .52), mat('dk', '#2c5f8f', .8), 40)
    for k in range(1, 6):
        a0 = k*math.pi/12; rr = 1.605*math.cos(a0); zz = Z+1.605*math.sin(a0); n = 60; tube('ln', [(X+rr*math.cos(j*2*math.pi/n), Y+rr*math.sin(j*2*math.pi/n), zz) for j in range(n+1)], [.018]*(n+1), line, 6, 1); c = 14-k*2
        for j in range(c): a = 2*math.pi*(j+.5*(k % 2))/c; a1 = a0-math.pi/12; tube('ln', [(X+1.605*math.cos(a)*math.cos(u), Y+1.605*math.sin(a)*math.cos(u), Z+1.605*math.sin(u)) for u in (a1, (a0+a1)/2, a0)], [.018]*3, line, 6, 2)


def castle():
    base('#5d6fc4', '#f7cfc6', (.55, .68, -.48), 3.6, (1, .82, .68), .8, '#c9a3d8', cloud='#ffe6e6', seed=3)
    soil = ground(noisy(mat('soil', '#5f6648', .95), '#4a4a3c', 1, .7, 14, .06)); P = pool(-2.9, 9.5, 2.8, 2.6); g = lambda x, y: .1*fbm(x, y, .4)+max(0, abs(x)-2.5)*.1+max(0, min(1, (y-13)/8))*2.0-.7*max(0, min(1, P(x, y)*2.4+.2)); o = land(g, soil, 300); ocean(lambda x, y: P(x, y)*4.5, '#1c2f55', '#5a7fa8', False, -.2, 7, 6, 12.6, .015, .4)
    path = lambda y: 1.0*math.sin(y*.22+.4)*min(1, max(0, y)/6); grass(o, 24000, .19, None, blade_mat('#3a5a34', '#8fa85c'), lambda c: 0 if c.y > 14 or P(c.x, c.y) > -.1 or abs(c.x-path(c.y)) < .75+.04*max(0, -c.y) else 1)
    slab = noisy(mat('slab', '#a39c98', .85), '#77706f', 2, .8, 10, .08)
    for k in range(60):
        y = -5.6+k*.36; x = path(y)+(-.36 if k % 2 else .36)+R.uniform(-.06, .06); ball('slab', (x, y, g(x, y)+.0), (.36, .26, .06), slab, 28, (0, 0, R.random()))
    st = bumpy(noisy(mat('wall', '#a59ca6', .92), '#7f7685', 1.2, .8, 8, .08), 3.2, .45); roof = noisy(mat('roof', '#4a4388', .6, 0, .1), '#322c60', 5, .7, 9, .08); glow = mat('glow', '#ffd46a', .5, emit=2.6); gold = mat('gold', '#ffcf4a', .25, metal=1)
    X, Y, Z = .4, 24, 1.8
    def tower(x, y, r, h, rh):
        tube('tw', [(x, y, Z-1), (x, y, Z+h)], [r, r*.94], st, 48, 2); tube('rim', [(x, y, Z+h-.1), (x, y, Z+h+.12), (x, y, Z+h+.5)], [r, r*1.2, r*1.2], st, 48, 4)
        n = 10
        for k in range(n): a = 2*math.pi*k/n; ball('mer', (x+math.cos(a)*r*1.1, y+math.sin(a)*r*1.1, Z+h+.62), (.2*r, .2*r, .28), st, 14)
        tube('roof', [(x, y, Z+h+.45), (x, y, Z+h+.5+rh*.45), (x, y, Z+h+.5+rh)], [r*1.22, r*.6, .02], roof, 48, 8); ball('tip', (x, y, Z+h+rh+.55), .13, gold, 20)
        for k in range(int(h/1.7)):
            for dx in ((-.3, .32) if r > 1 else (0,)): ball('win', (x+dx*r, y-r*.93, Z+1.3+k*1.6), (.15, .16, .3), glow, 24)
    def wall(x0, x1, y, h): 
        v = [(x, yy, z) for x in (x0, x1) for yy in (y-.4, y+.4) for z in (Z-1, Z+h)]; obj('w', v, [(0, 1, 5, 4), (4, 5, 7, 6), (6, 7, 3, 2), (2, 3, 1, 0), (1, 3, 7, 5)], st, False)
        for k in range(int((x1-x0)/.6)+1): ball('m', (x0+k*.6, y, Z+h+.12), (.2, .3, .26), st, 14)
    wall(X-4.6, X+4.6, Y, 2.6); tower(X, Y+1.8, 1.5, 6.6, 3.6); tower(X-2.6, Y+1, .95, 4.8, 2.7); tower(X+2.6, Y+1, .95, 5.4, 2.9); tower(X-4.8, Y, 1.05, 3.8, 2.5); tower(X+4.8, Y, 1.05, 4.2, 2.5); tower(X+.9, Y+.4, .6, 5, 2)
    ball('gate', (X, Y-.42, Z+.3), (.75, .1, 1.5), mat('gate', '#3a2350', .7), 40)
    bark = trunk_mat('#5a4a4a', '#3a3038'); G = [green('#a4568a'), green('#7f4a92'), green('#c47a9c')]; F = [green('#4f7a3e'), green('#3a6236')]
    for x, y, h, sd in [(-3.9, 2.9, 3.4, 1), (4.0, 3.2, 3.6, 2), (-6.6, 6.5, 4.6, 3), (6.8, 7, 4.8, 4), (5.4, 12, 4.4, 5)]: broad(x, y, g(x, y), h, .8, bark, G, 22000, .15, .2, sd)
    for x, y, n, z in [(-2.7, 1.2, 14, .7), (2.9, 1.3, 14, .7), (-4.6, 1.2, 16, .9), (5.0, 1.4, 16, .9), (-1.0, 7.3, 14, .7), (-5.6, 9, 14, .8)]: fern((x, y, g(x, y)), n, z, F)
    iron = mat('iron', '#2a2348', .4, metal=.6)
    for x, y in [(-1.95, 1.2), (2.1, 1.6), (.3, 6.6), (2.7, 7)]:
        z = g(x, y); tube('post', [(x, y, z-.1), (x, y, z+1.25)], [.06, .045], iron, 14, 3); ball('lamp', (x, y, z+1.42), (.15, .15, .19), glow, 24); ball('lt', (x, y, z+1.6), (.19, .19, .07), iron, 24); L = bpy.data.lights.new('p', 'POINT'); L.energy = 28; L.color = (1, .72, .32); L.shadow_soft_size = .15; q = bpy.data.objects.new('p', L); q.location = (x, y-.35, z+1.4); bpy.context.collection.objects.link(q)

def galaxy():
    base('#1d1a5c', '#b79be6', (.62, .6, -.5), 4, (1, .93, .95), .7, '#5b4bb0', cloud='#a884e0', space=1, seed=5, clear=.46, thick=.6)
    holes = [(-3.2, 1.2, .75), (3.3, .6, .85), (-1.6, 5.5, .9), (2.2, 5, .8), (-5.6, 5, 1.4), (6.2, 6, 1.6), (.3, 9.5, 1.2), (1.7, -4.3, .42), (-1.9, -3.4, .5)]
    def g(x, y):
        z = .14*fbm(x, y, .35)+max(0, abs(x)-3)*.07
        for a, b, r in holes:
            d = math.hypot(x-a, y-b)/r
            if d < 1.5: z += r*(.38*(d*d-1) if d < 1 else 0)+r*.17*math.exp(-((d-1)*5)**2)
        return z
    land(g, ground(noisy(mat('moon', '#a79fc4', .97), '#7b729f', .9, .9, 16, .08)), 420)
    def planet(p, r, a, b, sc, ring=None):
        m = noisy(mat('pl', a, .6, .1), b, sc, 0); t = m.node_tree
        for q in t.nodes:
            if q.type == 'TEX_NOISE' and ring: mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.15, .15, 3); l = q.inputs['Vector'].links[0]; s = l.from_socket; t.links.new(s, mp.inputs[0]); t.links.new(mp.outputs[0], q.inputs['Vector'])
        o = ball('pl', p, r, m, 96, (.4, .3, 0))
        if ring:
            v = []; f = []; n = 160; K = 5; rm = noisy(mat('ring', ring, .7), '#ffffff', 3, 0)
            for k in range(K+1):
                for j in range(n): an = 2*math.pi*j/n; w = r*lerp(1.4, 2.1, k/K); v.append((math.cos(an)*w, math.sin(an)*w, 0))
            f = [(k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j) for k in range(K) for j in range(n)]; q = obj('ring', v, f, rm); q.location = p; q.rotation_euler = (.42, .32, 0)
    planet((-6, 40, 15.5), 3.6, '#ff9a5c', '#ffd08a', 1.6, '#ffe2b0'); planet((8.6, 46, 19), 2.7, '#4fb7e8', '#7fe0c0', 1.6); planet((3.6, 60, 12.6), 1.6, '#ff86b5', '#ffc2d8', 2.2)
    cr = [mat('c1', '#5fe0ff', .08, .2, .6, emit=.4), mat('c2', '#ff7ad9', .08, .2, .6, emit=.25), mat('c3', '#a5ff8a', .08, .2, .6, emit=.2)]
    for i, (x, y, s) in enumerate([(-2.3, 2.4, 1.1), (2.4, 2.2, 1.0), (-4.4, 3, 1.5), (4.8, 2.8, 1.5), (-3, 9, 1.6), (4, 10, 1.7)]):
        for k in range(6):
            a = k*1.05; h = s*R.uniform(.5, 1.1); r = .13*s; dx = math.cos(a)*.24*s; dy = math.sin(a)*.24*s; z = g(x, y); tl = .55; v = [(x+dx+math.cos(j*math.pi/3)*r, y+dy+math.sin(j*math.pi/3)*r, z-.15) for j in range(6)]+[(x+dx*(1+tl*2)+math.cos(j*math.pi/3)*r*1.1, y+dy*(1+tl*2)+math.sin(j*math.pi/3)*r*1.1, z+h*.8) for j in range(6)]+[(x+dx*(1.3+tl*2), y+dy*(1.3+tl*2), z+h*1.08)]
            obj('cr', v, [(j, (j+1) % 6, 6+(j+1) % 6, 6+j) for j in range(6)]+[(6+j, 6+(j+1) % 6, 12) for j in range(6)], cr[i % 3], False)

def nodes(m):
    """short names for building a material by hand"""
    t = m.node_tree; N = t.nodes.new; K = t.links.new; b = t.nodes['Principled BSDF']
    def ma(op, p_, q_=0.): k = N('ShaderNodeMath'); k.operation = op; [K(e, k.inputs[i]) if hasattr(e, 'links') else setattr(k.inputs[i], 'default_value', e) for i, e in enumerate((p_, q_))]; return k.outputs[0]
    def rng(v_, a_, b_, c=0., d=1.): r_ = N('ShaderNodeMapRange'); r_.interpolation_type = 'SMOOTHSTEP'; K(v_, r_.inputs['Value']); [setattr(r_.inputs[k], 'default_value', q) for k, q in (('From Min', a_), ('From Max', b_), ('To Min', c), ('To Max', d))]; return r_.outputs[0]
    def mix(f, a, c_): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; [K(v, x.inputs[k]) if hasattr(v, 'links') else setattr(x.inputs[k], 'default_value', v) for k, v in (('Factor', f), ('A', a), ('B', c_))]; return x.outputs['Result']
    def nz(s, st=(1, 1, 1), det=8): g = N('ShaderNodeNewGeometry'); q = N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = s; q.inputs['Detail'].default_value = det; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; K(g.outputs['Position'], mp.inputs[0]); K(mp.outputs[0], q.inputs['Vector']); return q.outputs[0]
    return b, N, K, ma, rng, mix, nz

def molten(m, crack=False):
    """lava: glowing orange with a dark crust that has broken into plates. crack: dark rock with only thin glowing lines"""
    b, N, K, ma, rng, mix, nz = nodes(m); g = N('ShaderNodeNewGeometry'); wob = nz(1.1, det=4); v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .8 if crack else 1.5
    ad = N('ShaderNodeVectorMath'); ad.operation = 'ADD'; sc = N('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = .9; cb = N('ShaderNodeCombineXYZ'); K(wob, cb.inputs[0]); K(nz(1.3, (1, 1, 2), 4), cb.inputs[1]); K(cb.outputs[0], sc.inputs[0]); K(g.outputs['Position'], ad.inputs[0]); K(sc.outputs[0], ad.inputs[1]); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, .62, 1); K(ad.outputs[0], mp.inputs[0]); K(mp.outputs[0], v.inputs['Vector'])
    if crack: hot = ma('MULTIPLY', rng(v.outputs['Distance'], .004, .03, 1., 0.), rng(nz(.5, det=2), .5, .62))
    else: hot = ma('MAXIMUM', rng(v.outputs['Distance'], .03, .2, 1., 0.), rng(nz(.8, det=3), .5, .72, 0., .95))
    if crack: base_ = b.inputs['Base Color'].links[0].from_socket; K(mix(hot, (0, 0, 0, 1), lin('#ff5a10')), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.4; return m
    rp = N('ShaderNodeValToRGB'); K(ma('ADD', hot, ma('MULTIPLY', ma('SUBTRACT', nz(6), .5), .35)), rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = .12; e[0].color = lin('#1c0c0a'); e[1].position = 1; e[1].color = lin('#ffd24a'); [setattr(e.new(p), 'color', lin(c)) for p, c in ((.34, '#7a1408'), (.62, '#ff4a0c'))]
    K(rp.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.9; b.inputs['Base Color'].default_value = lin('#1c0c0a')
    for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
    return m

def volcano():
    base('#5d6fae', '#ffd3a0', (.6, .6, -.5), 3.6, (1, .84, .66), .75, '#f3a582', cloud='#ffe0cf', seed=7, clear=.47)
    path = lambda y: .5+1.5*math.sin(y*.24+.2)*min(1, max(0, y-1)/6); W = lambda y: 1.25+.05*max(0, y); P = lambda x, y: min((W(y)-abs(x-path(y)))/W(y), (y-1.6)/1.2, (25-y)/3)+.16*noise.noise(Vector((x*1.1, y*1.1, 2)))
    H = lambda x, y: .2*fbm(x, y, .45)+max(0, abs(x)-2.4)*.16+(.12*noise.noise(Vector((x*2.2, y*2.2, 1))) if y > -9 else 0)-.7*max(0, min(1, P(x, y)*2.6+.35))
    rock_ = ground(noisy(mat('basalt', '#4a4148', .88), '#2a2429', 1.1, 1, 9, .14)); land(H, molten(rock_, True), 330)
    m = ocean(lambda x, y: P(x, y)*4, '#1c0c0a', '#ff5a10', False, -.22, 9, .8, 26, .03, .5).data.materials[0]; molten(m); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 1
    st = noisy(mat('rock', '#4d4349', .8), '#231d22', 2, 1, 8, .16)
    # the mountain, with lava running down it
    X, Y = 1.0, 46; v = []; f = []; n = 160; K = 90; R0 = 17; h = 15.5
    for k in range(K+1):
        t = k/K
        for j in range(n):
            a = 2*math.pi*j/n; q = Vector((math.cos(a)*1.6, math.sin(a)*1.6, t*2)); r = R0*((1-t)**1.35*.88+.12)*(1+.13*noise.noise(q*1.5)*(1-t*.6)+.05*noise.noise(Vector((a*9, t*1.5, 3)))*(1-t)); v.append((X+math.cos(a)*r, Y+math.sin(a)*r, t*h-.6+.35*noise.noise(Vector((a*3, 0, 1)))*t))
    f = [(k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j) for k in range(K) for j in range(n)]; mt = noisy(mat('mount', '#6a5560', .95), '#3b2f38', .45, 1, 1.6, .6)
    b, N, K_, ma, rng, mix, nz = nodes(mt); g = N('ShaderNodeNewGeometry'); sp = N('ShaderNodeSeparateXYZ'); K_(g.outputs['Position'], sp.inputs[0]); dx = ma('SUBTRACT', sp.outputs['X'], X); wav = ma('MULTIPLY', ma('SUBTRACT', nz(.35, (0.2, 0.2, 1), 4), .5), 7.); hot = None
    for sl, wd, lo in ((.05, .62, 1.5), (-.42, .4, 5.), (.36, .36, 7.)):
        c = ma('ADD', ma('MULTIPLY', ma('SUBTRACT', float(h), sp.outputs['Z']), sl), ma('MULTIPLY', wav, .32)); s = ma('MULTIPLY', rng(ma('ABSOLUTE', ma('SUBTRACT', dx, c)), wd*.4, wd, 1., 0.), rng(sp.outputs['Z'], lo, lo+3)); hot = s if hot is None else ma('MAXIMUM', hot, s)
    hot = ma('MAXIMUM', hot, rng(sp.outputs['Z'], h-1.5, h-.7)); K_(mix(ma('MULTIPLY', hot, rng(nz(2.2), .3, .55, .45, 1.)), (0, 0, 0, 1), lin('#ff5c14')), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.6
    obj('mt', v, f, mt); ball('pool', (X, Y, h-1.1), (1.9, 1.9, .2), molten(mat('hot', '#ff6a18', .5)), 48)
    ash = mat('ash', '#8a7078', 1, .3); ash2 = mat('ash', '#c79a8c', 1, .3); q = random.Random(9)
    for k in range(46):
        t = k/46; o = ball('puff', (X+t*6.5+q.uniform(-1, 1)*(.6+t*2.4), Y+q.uniform(-1, 1)*(1+t*2), h+.3+t*7.5+q.uniform(-.4, .4)), 1.0+t*2.3*q.uniform(.7, 1.1), ash if q.random() < .55 else ash2, 40)
        for p in o.data.vertices: c = p.co.normalized(); p.co = p.co*(1+.28*noise.noise(c*2.2+Vector((k, 0, 0)))+.14*noise.noise(c*6+Vector((k, 3, 0))))
    far = noisy(mat('mount', '#8a6f80', .95), '#5f4c5e', .5, .8, 1.6, .5)
    for x, y, r, hh in [(-21, 58, 13, 8), (25, 60, 14, 9), (-34, 66, 16, 11)]: tube('far', [(x, y, -1), (x+.5, y, hh*.55), (x, y, hh)], [r, r*.42, r*.1], far, 60, 10)
    # spikes of black glass, burnt trees and the first ferns to grow back
    gl = mat('glass', '#17131c', .06, 0, 1)
    for x, y, s, l in [(-2.3, 1.7, 1.0, -.25), (-2.6, 1.3, .65, -.4), (-2.0, 1.4, .5, .12), (2.7, 1.2, .95, .28), (3.05, 1.5, 1.35, .15), (2.35, 1.5, .5, -.1), (-5.2, 4.2, 1.9, -.3), (-4.7, 4, 1.2, .1), (5.6, 4.6, 2.0, .35), (6.2, 4.2, 1.3, .5)]:
        z = H(x, y); n_ = 5; v = [(x+math.cos(j*2*math.pi/n_+s)*.24*s, y+math.sin(j*2*math.pi/n_+s)*.24*s, z-.2) for j in range(n_)]+[(x+l*.6+math.cos(j*2*math.pi/n_+s)*.17*s, y+math.sin(j*2*math.pi/n_+s)*.17*s, z+.9*s) for j in range(n_)]+[(x+l, y, z+1.6*s)]; obj('spike', v, [(j, (j+1) % n_, n_+(j+1) % n_, n_+j) for j in range(n_)]+[(n_+j, n_+(j+1) % n_, 2*n_) for j in range(n_)], gl, False)
    char = trunk_mat('#2b2426', '#15100f'); q = random.Random(3)
    def burnt(p, d, l, r, k):
        e = p+d*l; m_ = p.lerp(e, .5)+Vector((q.uniform(-.08, .08), 0, 0))*l; tube('br', [p, m_, e], [r, r*.75, r*.5], char, 12, 6)
        if k < 4:
            for s in range(2+(k == 0)): burnt(p.lerp(e, q.uniform(.6, 1)), (d+Vector((q.uniform(-.9, .9), q.uniform(-.5, .5), q.uniform(-.05, .4)))).normalized(), l*q.uniform(.5, .72), r*.5, k+1)
    for x, y, h_ in [(-3.6, 2.6, 2.0), (4.2, 3.0, 2.2), (-6.8, 7.5, 2.8), (7.6, 9, 3)]: burnt(Vector((x, y, H(x, y)-.1)), Vector((.06, 0, 1)).normalized(), h_, .15*h_/2, 0)
    G = [green('#4f7a34'), green('#6f9a3c')]
    for x, y, n_, z in [(-3.3, .9, 14, .6), (3.7, .7, 14, .65), (-4.9, 1.8, 14, .7), (5.2, 2, 14, .75), (-2.9, 3.4, 12, .5)]: fern((x, y, H(x, y)), n_, z, G)
    for i, (x, y, r) in enumerate([(-1.9, .7, .22), (-3.7, .2, .4), (2.2, .6, .24), (4.4, .5, .45), (-1.7, 4.4, .4), (3.2, 5.6, .5), (-7.5, 10, 1.3), (8, 12, 1.6), (2.0, -3.9, .13), (-1.8, -4.4, .11)]): rock((x, y, H(x, y)), r, st, .75, i+31)
    L = bpy.data.lights.new('p', 'POINT'); L.energy = 30; L.color = (1, .4, .12); L.shadow_soft_size = 1; o = bpy.data.objects.new('p', L); o.location = (.6, 5, 1.2); bpy.context.collection.objects.link(o)

def box(x0, y0, z0, x1, y1, z1, m, name='box'):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; return obj(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False)

def windows(col, lamp, w=.42, h=.5, lit=.4):
    """a glass tower: rows of windows, some of them lit"""
    m = mat('glow', col, .12, 0, .3, .55); b, N, K, ma, rng, mix, nz = nodes(m); g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); K(g.outputs['Position'], s.inputs[0]); u = ma('DIVIDE', ma('ADD', s.outputs['X'], s.outputs['Y']), w); z = ma('DIVIDE', s.outputs['Z'], h); cb = N('ShaderNodeCombineXYZ'); K(ma('FLOOR', u), cb.inputs[0]); K(ma('FLOOR', z), cb.inputs[1]); wn = N('ShaderNodeTexWhiteNoise'); K(cb.outputs[0], wn.inputs['Vector'])
    pane = ma('MULTIPLY', ma('LESS_THAN', ma('ABSOLUTE', ma('SUBTRACT', ma('FRACT', u), .5)), .4), ma('LESS_THAN', ma('ABSOLUTE', ma('SUBTRACT', ma('FRACT', z), .5)), .36)); on = ma('MULTIPLY', pane, ma('LESS_THAN', wn.outputs['Value'], lit)); K(mix(pane, lin('#2a3340'), lin(col)), b.inputs['Base Color']); K(mix(on, (0, 0, 0, 1), [c*.38 for c in lin(lamp)[:3]]+[1]), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .7; return m

def city():
    base('#2f7fd0', '#dff0f8', (.6, .6, -.55), 4, (1, .95, .86), .9, '#9fd0ee', seed=9, clear=.52)
    # a square with a canal running into the city
    can = lambda x, y: min(1.9-abs(x-.2), (y-1.9), (60-y)); pv = mat('paving', '#b9bfc6', .5); b, N, K, ma, rng, mix, nz = nodes(pv); g = N('ShaderNodeNewGeometry'); br = N('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.1; br.inputs['Color1'].default_value = lin('#aeb6bf'); br.inputs['Color2'].default_value = lin('#8f99a5'); br.inputs['Mortar'].default_value = lin('#4b5563'); br.inputs['Mortar Size'].default_value = .012; K(g.outputs['Position'], br.inputs['Vector']); K(mix(rng(nz(1.4), .35, .7, 0., .35), br.outputs['Color'], lin('#6d7682')), b.inputs['Base Color']); K(rng(nz(2.5), .35, .65, .22, .6), b.inputs['Roughness'])
    for x0, y0, x1, y1 in [(-60, -9, 60, 1.9), (-60, 1.9, -1.7, 70), (2.1, 1.9, 60, 70)]: box(x0, y0, -1.2, x1, y1, 0, pv)
    ocean(lambda x, y: max(.6, can(x, y))*3, '#0c4a66', '#2f8fa8', False, -.32, 5, 1.9, 60, .012, .35)
    edge = mat('edge', '#d9dee4', .4); cy = mat('glow', '#39e6ff', .3, emit=2); pk = mat('glow', '#ff4fc3', .3, emit=2); ye = mat('glow', '#ffc93c', .3, emit=2); lime = mat('glow', '#9dff57', .3, emit=2); steel = mat('steel', '#8d99a8', .25, metal=1); dk = mat('dark', '#232b38', .35, 0, .4, .4)
    for x in (-1.78, 2.02): box(x-.07, 1.85, 0, x+.21, 60, .14, edge); box(x+(.2 if x < 0 else -.09), 1.85, .02, x+(.23 if x < 0 else -.06), 60, .06, cy)
    box(-1.85, 1.75, 0, 2.23, 1.95, .14, edge)
    T = [windows('#3f7fae', '#ffd98a'), windows('#5a6fae', '#8fe8ff', .5, .55, .3), windows('#4a9a9a', '#fff0c0', .36, .42, .34), windows('#8a6fae', '#ffb0e0', .46, .6, .34)]; q = random.Random(12)
    def tower(x, y, w, d, h, m, neon, top=0):
        box(x-w, y-d, 0, x+w, y+d, h, m)
        for sx in (-1, 1): box(x+sx*w-.05, y-d-.05, 0, x+sx*w+.05, y-d+.02, h+.1, neon)
        box(x-w-.05, y-d-.06, h, x+w+.05, y-d+.02, h+.14, neon); box(x-w*.8, y-d*.8, h, x+w*.8, y+d*.8, h+.5, dk)
        if top == 1: tube('mast', [(x, y, h), (x, y, h+1.4), (x, y, h+3)], [.12, .07, .02], steel, 12, 3); ball('tip', (x, y, h+3), .13, pk, 16)
        if top == 2: box(x-w*.55, y-d*.55, h+.5, x+w*.55, y+d*.55, h+2.4, m); box(x-w*.55, y-d*.58, h+2.4, x+w*.55, y-d*.5, h+2.55, neon)
        if top == 3: ball('dome', (x, y, h+.4), (w*.8, d*.8, w*.7), m, 48)
    for x, y, w, d, h, m, n, t in [(-4.9, 12, 1.4, 1.6, 7.5, 0, pk, 1), (5.4, 13, 1.5, 1.6, 9, 1, cy, 2), (-8.6, 16, 1.8, 2, 11.5, 1, cy, 3), (9.4, 17, 1.8, 2, 10, 2, lime, 1), (-5.4, 22, 1.7, 2, 13, 2, ye, 2), (5.8, 24, 1.8, 2, 14.5, 3, pk, 1), (-11, 28, 2.4, 2, 17, 3, pk, 1), (12, 30, 2.4, 2, 19, 0, ye, 2), (-5.2, 36, 2, 2, 19, 0, cy, 1), (6.4, 40, 2.2, 2, 18, 2, cy, 3), (-14, 44, 3, 2, 23, 1, ye, 2), (17, 46, 3, 2, 25, 3, lime, 1), (.4, 68, 2.6, 2, 27, 1, pk, 1), (-7, 60, 2.6, 2, 24, 3, lime, 3), (8, 62, 2.6, 2, 26, 0, ye, 2)]: tower(x, y, w, d, h, T[m], n, t)
    for x, y in [(-3.0, 9.8), (3.7, 10.4)]: box(x-.75, y-1, 0, x+.75, y+1, 2.6, dk); box(x-.6, y-1.04, .3, x+.6, y-1, 1.5, T[0]); box(x-.78, y-1.3, 1.75, x+.78, y-.95, 1.85, pk if x < 0 else lime)
    # signs: a snake, stars and bars, no words to read
    tube('sg', [(-3.55, 10.36, 6.4+0), (-3.2, 10.34, 5.9), (-3.95, 10.34, 5.3), (-3.2, 10.34, 4.7), (-3.9, 10.34, 4.1), (-3.5, 10.34, 3.6)], [.1, .1, .1, .1, .08, .03], lime, 12, 10); ball('hd', (-3.6, 10.3, 6.45), (.2, .12, .15), lime, 20)
    for k in range(4): tube('st', [(4.6+k*.55, 11.35, 6.9-.0), (4.6+k*.55, 11.35, 6.3-k*.35), (4.6+k*.55, 11.35, 5.7-k*.5)], [.08]*3, ye, 8, 3)
    # flying cars and a rail between the towers
    tube('rail', [(-14, 20, 5.6), (-5, 19, 5.2), (5, 19, 5.2), (14, 20, 5.6)], [.16]*4, steel, 12, 14); 
    for k, c in enumerate((pk, cy, pk)): ball('train', (-2.6+k*1.5, 18.9, 5.62), (.72, .32, .3), edge, 32); box(-3.1+k*1.5, 18.56, 5.6, -2.1+k*1.5, 18.6, 5.76, T[0]); 
    for x, y, z, c, s in [(-1.6, 15, 8.6, '#ff6a3c', 1), (2.6, 22, 10.6, '#3cc8ff', -1), (.4, 30, 14.5, '#ffd23f', 1)]:
        p = mat('car', c, .12, 0, 1, .3); ball('car', (x, y, z), (.72, .34, .2), p, 40); ball('cab', (x-.05*s, y, z+.16), (.36, .26, .2), mat('cab', '#14202e', .05, 0, 1), 32); ball('li', (x+.68*s, y-.1, z), .07, ye, 12); ball('li', (x-.68*s, y-.1, z), .07, pk, 12); ball('jet', (x, y, z-.2), (.4, .22, .05), cy, 20)
    # trees in glowing pots, and lamps
    bark = trunk_mat('#6b5a4c', '#463a32'); G = [green('#3f8f4a'), green('#5aa84a'), green('#2f7544')]; F = [green('#4f9a50'), green('#357a44')]
    for x, y, h, sd in [(-3.7, 2.7, 3.0, 1), (4.1, 2.9, 3.1, 2), (-6.5, 6, 3.8, 3), (6.9, 6.4, 3.9, 4), (-3.4, 15.5, 3, 5), (3.9, 16.5, 3, 6)]:
        tube('pot', [(x, y, 0), (x, y, .3), (x, y, .55)], [.62, .72, .74], dk, 40, 4); tube('ri', [(x, y, .5), (x, y, .56)], [.76, .76], cy if sd % 2 else pk, 40, 1); broad(x, y, .5, h, .7, bark, G, 18000, .15, .13, sd)
    for x, y in [(-2.6, 1.4), (2.9, 1.3), (-4.9, .9), (5.3, 1.0)]: tube('pot', [(x, y, 0), (x, y, .2), (x, y, .34)], [.3, .36, .37], edge, 32, 4); fern((x, y, .32), 14, .62, F)
    for x, y in [(-2.25, 3.2), (2.6, 3.4), (-2.3, 7.5), (2.7, 7.7)]:
        s = 1 if x < 0 else -1; tube('post', [(x, y, 0), (x, y, 1.3), (x+.1*s, y, 1.9), (x+.45*s, y, 2.0)], [.05, .04, .035, .03], steel, 12, 8); ball('lamp', (x+.5*s, y, 1.97), (.17, .12, .05), ye, 20); L = bpy.data.lights.new('p', 'POINT'); L.energy = 26; L.color = (.6, .85, 1); L.shadow_soft_size = .1; o = bpy.data.objects.new('p', L); o.location = (x+.5*s, y-.1, 1.85); bpy.context.collection.objects.link(o)

def mask():
    """flat colours for scene.js: red water, green leaves, blue sky"""
    sc = bpy.context.scene; sc.cycles.samples = 6; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; k = SIZE and 480/sc.render.resolution_x; sc.render.resolution_percentage = max(1, int(100*min(1, k)))
    for m in bpy.data.materials:
        if not m.node_tree: continue
        n = m.name.split('.')[0]; T = m.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial'); e = T.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = {'sea': (1, 0, 0, 1), 'leaf': (0, 1, 0, 1), 'blade': (0, .5, 0, 1)}.get(n, (0, 0, 0, 1)); T.links.new(e.outputs[0], o.inputs[0])
    T = sc.world.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputWorld'); e = T.nodes.new('ShaderNodeBackground'); e.inputs[0].default_value = (0, 0, 1, 1); T.links.new(e.outputs[0], o.inputs[0])

if __name__ == '__main__':
    import time
    os.makedirs(OUT, exist_ok=True)
    for i in IDS:
        # 0-7: the places. 10-17: their ground from above, for the snake game. 20-27: a rock for each.
        # 30-37: the places in a tall shape for phones, with the ground starting near the middle. 40: the cauldron.
        t = time.time(); w = i % 10; R.seed(4+w); sc = bpy.context.scene; name = f'{"wbrpc"[i//10]}{w}'
        if i < 20 or 30 <= i < 38: [beach, jungle, desert, frost, castle, galaxy, volcano, city][w]()
        if 10 <= i < 20:
            for o in list(bpy.data.objects):
                if o.type == 'MESH' and o.name.split('.')[0] in ('st', 'shell', 'slab'): bpy.data.objects.remove(o)
            c = bpy.context.scene.camera; c.data.type = 'ORTHO'; c.data.ortho_scale = 4.6; c.location = (0, -2.9, 6); c.rotation_euler = (0, 0, 0)
        if 30 <= i < 38:
            sc = bpy.context.scene; sc.render.resolution_x = SIZE; sc.render.resolution_y = int(SIZE*1.7); c = sc.camera; c.data.sensor_fit = 'HORIZONTAL'; c.data.lens = 48; c.data.shift_y = -.44; c.rotation_euler = (math.radians(90), 0, 0)
        if i == 40:
            base('#cfe8ff', '#ffffff', (.45, .5, -.9), 3.2); sc = bpy.context.scene; sc.render.film_transparent = True; pot = bumpy(mat('pot', '#3a4252', .32, 0, .4, .55), 5, .12); n = 96
            prof = [(0, 0), (.6, .02), (1.0, .22), (1.27, .62), (1.32, 1.0), (1.2, 1.36), (1.1, 1.5), (1.2, 1.6), (1.32, 1.66), (1.32, 1.78), (1.2, 1.82), (1.08, 1.72), (1.04, 1.5), (1.0, 1.4)]; v = []; P = []
            for a, b in zip(prof, prof[1:]): P += [(lerp(a[0], b[0], k/6), lerp(a[1], b[1], k/6)) for k in range(6)]
            for q, z in P:
                for j in range(n): a = 2*math.pi*j/n; v.append((math.cos(a)*q, math.sin(a)*q, z))
            obj('pot', v, [(k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j) for k in range(len(P)-1) for j in range(n)], pot)
            brew = mat('brew', '#d8d8d8', .15, .3, .6); d = ball('brew', (0, 0, 1.55), (1.1, 1.1, .03), brew, 64)
            for a in (.9, 2.2, 3.9, 5.4): tube('leg', [(math.cos(a)*.85, math.sin(a)*.85, .2), (math.cos(a)*1.1, math.sin(a)*1.1, -.1), (math.cos(a)*1.2, math.sin(a)*1.2, -.32)], [.16, .13, .15], pot)
            for s_ in (-1, 1): tube('ring', [(s_*1.25, 0, 1.4), (s_*1.6, -.05, 1.3), (s_*1.62, -.05, .95), (s_*1.3, 0, .85)], [.06]*4, mat('brass', '#e0a83a', .25, metal=1), 16, 10)
            c = sc.camera; c.data.lens = 62; c.location = (0, -6.4, 3.5); c.rotation_euler = (math.radians(67), 0, 0)
        if 20 <= i < 28:
            base('#cfe8ff', '#ffffff', (.45, .5, -.9), 3.4); bpy.context.scene.render.film_transparent = True; a, b = [('#c9b397', '#93806c'), ('#8f9a7a', '#5d7d3c'), ('#c9743c', '#9a4f28'), ('#dff4ff', '#9fd0ee'), ('#8d80bd', '#5f5394'), ('#b9a8ee', '#7f6cc4'), ('#8a7680', '#ff7a30'), ('#7fd8ee', '#4a7fd0')][w]
            rock((0, 0, 0), 1, noisy(mat('rock', a, .85), b, 1.6, .7, 5, .16), .85, w+3); c = bpy.context.scene.camera; c.data.lens = 60; c.location = (0, -4.2, 4.2); c.rotation_euler = (math.radians(45), 0, 0)
        if i >= 30: DAY['moon'] = (-.05, .95, .2)    # a phone shows less sky
        def shot(tag):
            bpy.context.scene.render.filepath = f'{OUT}/{name}{tag}.png'; bpy.ops.render.render(write_still=True); print('done', name+tag, round(time.time()-t, 1), flush=True)
        shot('')
        if i < 8 or i >= 30 and i < 38:
            for tag, when in (('e', 'dusk'), ('n', 'night')):
                if os.environ.get('ONLY', 'en').find(tag) >= 0: sky(when, DAY); shot(tag)
            mask(); shot('k')
