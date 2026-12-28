"""Render the six places with Blender's Cycles.  pip install bpy pillow
usage: python tools/worlds.py OUT_DIR SIZE SAMPLES [index ...]
The middle of each picture stays clear, because Sssid stands there and a phone shows only the middle."""
import bpy, math, random, sys, os
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monsters as M
from monsters import lin, mat, bumpy, obj, ball, tube, lerp
OUT, SIZE, SAMPLES = M.OUT, M.SIZE, M.SAMPLES
IDS = [int(a) for a in sys.argv[4:]] or range(6)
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
    m = mat('leaf', c, .38, 0, .15); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = trans; b.inputs['Subsurface Radius'].default_value = (.1, .2, .04); return m

def palm(p, h, lean, trunk, greens, size=1.7, n=13):
    x, y, z = p; pts = [(x, y, z-.2), (x+lean*.25, y, z+h*.35), (x+lean*.6, y, z+h*.7), (x+lean, y, z+h)]; tube('trunk', pts, [.2, .15, .125, .12], trunk, 20, 14)
    for k in range(n): leaf(pts[-1], k*2*math.pi/n+R.uniform(-.15, .15), size*R.uniform(.85, 1.1), size*.27, greens[k % len(greens)], R.uniform(.35, .8), R.uniform(.95, 1.35), 14, 0, 26)
    for k in range(4): ball('nut', (x+lean+.14*math.cos(k*1.6), y+.14*math.sin(k*1.6)-.05, z+h-.13), .11, mat('nut', '#6b3f1d', .6), 20)

def bush(p, n, size, greens, w=.2):
    for k in range(n): leaf(p, k*2.4+R.random(), size*R.uniform(.7, 1.1), size*w, greens[k % len(greens)], R.uniform(.9, 1.7), R.uniform(.5, 1.25))

def grass(o, count, length, cols, m_slot_mat, where=None):
    o.data.materials.append(m_slot_mat); vg = o.vertex_groups.new(name='d')
    for q in o.data.vertices: vg.add([q.index], where(q.co) if where else 1, 'REPLACE')
    bpy.context.view_layer.objects.active = o; ps = o.modifiers.new('g', 'PARTICLE_SYSTEM').particle_system; s = ps.settings; s.type = 'HAIR'; s.count = count; s.hair_length = length; s.hair_step = 3; s.child_type = 'INTERPOLATED'; s.rendered_child_count = 9; s.child_percent = 1; s.child_length = 1
    s.use_advanced_hair = True; s.normal_factor = .01; s.factor_random = .012; s.roughness_2 = .06; s.roughness_endpoint = .05; s.root_radius = 1; s.tip_radius = .1; s.radius_scale = .012; s.material = len(o.data.materials); ps.vertex_group_density = 'd'; return ps

def blade_mat(a, b):
    m = mat('blade', a, .5); t = m.node_tree; h = t.nodes.new('ShaderNodeHairInfo'); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['A'].default_value = lin(a); x.inputs['B'].default_value = lin(b); t.links.new(h.outputs['Intercept'], x.inputs['Factor']); t.links.new(x.outputs['Result'], t.nodes['Principled BSDF'].inputs['Base Color']); return m

def cloud(p, s, seed, col='#ffffff'):
    m = mat('cloud', col, 1, .2, emit=.35); r = random.Random(seed)
    for k in range(9): a = r.uniform(-1, 1); ball('cl', (p[0]+a*s*1.5, p[1]+r.uniform(-.3, .3)*s, p[2]+r.uniform(0, .5)*s*(1-abs(a))), s*r.uniform(.4, .75)*(1.1-abs(a)*.6), m, 32)

def base(top, low, sun_dir, sun_pow=3.4, sun_col=(1, .93, .8), fill=.9, mid=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 7; c.use_adaptive_sampling = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE; sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); rp = t.nodes.new('ShaderNodeValToRGB'); t.links.new(tc.outputs['Generated'], sp.inputs[0]); t.links.new(sp.outputs['Z'], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0])
    e = rp.color_ramp.elements; e[0].position = 0; e[0].color = lin(low); e[1].position = .42; e[1].color = lin(top)
    if mid: q = e.new(.14); q.color = lin(mid); bg.inputs[1].default_value = fill
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun_pow; l.angle = .06; l.color = sun_col; o = bpy.data.objects.new('sun', l); o.rotation_euler = Vector(sun_dir).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); cam.lens = 34; o = bpy.data.objects.new('c', cam); o.location = (0, -9, 2.7); o.rotation_euler = (math.radians(84), 0, 0); sc.collection.objects.link(o); sc.camera = o; return sc

def beach():
    base('#8fd8ff', '#fff3cf', (.55, .75, -.8), 3.6, mid='#c4efff')
    sand = noisy(mat('sand', '#f7d99a', .9), '#eebf72', 1.6, .5, 26, .05)
    shore = lambda x: 2.6+.5*math.sin(x*.45)+.2*math.sin(x*1.3+1)
    land(lambda x, y: .035*math.sin(y*4+fbm(x, y, .4)*4)*(1 if y < 2 else 0)+.12*fbm(x, y, .35)-max(0, y-shore(x)+.6)*.16, sand)
    sea = mat('sea', '#19b3c9', .06, 0, .4); b = sea.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = .25
    noisy(sea, '#0c86b8', .22, .25, 2.2, .12); s = land(lambda x, y: -.13+.045*math.sin(y*1.1+math.sin(x*.4)*1.5)*min(1, max(0, y-3)/4), sea, 160, 60, 1.2, 90)
    foam = mat('foam', '#ffffff', .6, .3)
    for off, wd in ((.0, .13), (.75, .06)):
        v = []; f = []
        for j in range(400):
            x = (j/399-.5)*40; y = shore(x)+off-.0+.1*noise.noise(Vector((x*2, off, 0))); w = wd*(1+1.3*abs(noise.noise(Vector((x*3, off+4, 0))))); v += [(x, y-w, -.105), (x, y+w, -.1)]
        for j in range(399): f.append((j*2, j*2+2, j*2+3, j*2+1))
        obj('foam', v, f, foam)
    tr = bumpy(mat('trunk', '#a9774a', .8), 7, .5); G = [green('#3fa845'), green('#2f8f3c'), green('#66c04a')]
    palm((-3.0, 1.2, 0), 3.7, 1.0, tr, G); palm((-4.6, 2.2, 0), 3.0, -.6, tr, G, 1.5); palm((3.5, 1.8, 0), 3.3, -.8, tr, G); palm((5.6, .4, 0), 2.7, .5, tr, G, 1.5)
    st = noisy(mat('rock', '#b9a58c', .85), '#8d7a68', 2, .6, 9, .1)
    for i, (x, y, r) in enumerate([(-2.5, 1.9, .42), (-3.3, .7, .3), (2.9, 1.2, .38), (3.5, .5, .25), (2.2, 2.4, .2)]): rock((x, y, .05), r, st, .7, i)
    isl = noisy(mat('isl', '#5fae5a', .9), '#3f8a4c', .6, 0); rock((-5, 34, -.3), 4.2, isl, .5, 7); rock((7, 44, -.4), 6, isl, .42, 3)
    for p, s, k in [((-7, 40, 11), 2.2, 1), ((6, 44, 13.5), 2.6, 2), ((1, 60, 9), 2.4, 3)]: cloud(p, s, k)
    star = mat('star', '#ff7a4d', .7, .2); 
    for (x, y, r) in [(-1.7, -3.3, .2), (2.1, -4.4, .16)]:
        for k in range(5): a = k*2*math.pi/5+.3; tube('st', [(x, y, .05), (x+math.cos(a)*r*.6, y+math.sin(a)*r*.6, .06), (x+math.cos(a)*r*1.2, y+math.sin(a)*r*1.2, .02)], [r*.33, r*.24, r*.07], star, 12)
    sh = mat('shell', '#ffd9e2', .3, .3, .4)
    for (x, y, r) in [(1.5, -2.6, .13), (-2.3, -4.8, .1), (.9, -5.2, .08)]: q = ball('shell', (x, y, .05), (r, r*.8, r*.5), sh, 32)

def jungle():
    base('#a9e4b0', '#f4ffc4', (.45, .8, -.85), 3.8, (1, .95, .75), .8)
    soil = noisy(mat('moss', '#6fae3c', .95), '#4e8f2e', 1.2, .6, 14, .08); o = land(lambda x, y: .12*fbm(x, y, .4)+(max(0, abs(x)-2.6)*.12), soil)
    grass(o, 26000, .22, None, blade_mat('#2f7a26', '#a5d84a'), lambda c: (0 if c.y > 9 else 1)*(.25 if abs(c.x) < 1.6 and c.y < 1 else 1))
    G = [green('#2f9a45'), green('#1f7f3c'), green('#58b83f'), green('#8ccc3f')]; bark = noisy(bumpy(mat('bark', '#7b5a3a', .9), 4, .7), '#5b6b34', 1.5, 0)
    for x, y, r, l in [(-3.6, 3.4, .5, .3), (-6.4, 6, .7, -.2), (3.9, 3.8, .55, -.35), (6.8, 7, .8, .2), (-2.2, 11, .5, .1), (2.6, 13, .55, 0), (.2, 19, .6, .1), (-5, 15, .7, 0), (5.4, 17, .8, 0)]:
        tube('tree', [(x-.35, y, -.3), (x, y, 1), (x+l, y, 5), (x+l*1.5, y, 24)], [r*1.6, r, r*.85, r*.8], bark, 28, 12)
        for k in range(5): a = k*1.3+x; tube('root', [(x, y, .5), (x+math.cos(a)*r*1.5, y+math.sin(a)*r*1.5, .12), (x+math.cos(a)*r*2.7, y+math.sin(a)*r*2.7, -.1)], [r*.5, r*.3, .04], bark, 12, 6)
    for x, y, n, s in [(-2.7, 1.6, 12, 1.5), (-4.4, .9, 13, 1.7), (2.9, 1.8, 12, 1.5), (4.6, .8, 13, 1.8), (-3.4, 5.5, 12, 1.8), (3.3, 6, 12, 1.9), (0, 9.5, 12, 1.5), (-1.7, 8, 10, 1.3), (1.6, 8.6, 10, 1.4)]: bush((x, y, 0), n, s, G, .19)
    for x, y, z, s in [(-3.4, 2.9, 5.0, 2), (3.7, 3.2, 5.2, 2), (-5.2, 4.5, 6, 2.6), (5.6, 5, 6.2, 2.6), (-1.6, 10, 7.2, 2.8), (2.2, 12, 7.6, 3)]:
        for k in range(11): leaf((x, y, z), k*.6+R.random(), s*R.uniform(.8, 1.1), s*.22, G[k % 4], .25, 1.0)
    # a wall of leaves behind and a roof of leaves above
    far = [green('#7cc06a'), green('#93cf78'), green('#67b05e')]
    for k in range(46): rock((R.uniform(-22, 22), R.uniform(24, 34), R.uniform(-.5, 9)), R.uniform(2, 3.6), far[k % 3], .9, k)
    for k in range(150):
        x = R.uniform(-11, 11); y = R.uniform(2, 15); z = 6.0+y*.42+abs(R.gauss(0, 1.2))-abs(x)*.1; leaf((x, y, z), R.uniform(0, 6.3), R.uniform(1.6, 2.8), .42, G[k % 4], .1, .9)
    vine = mat('vine', '#4d7f2c', .8)
    for x0, x1, y, z, d in [(-3.4, 3.7, 3.2, 5.6, 1.1), (-5.6, -1.5, 5.5, 6, 1.3), (1.4, 6, 6, 6.4, 1.4)]: tube('vine', [(x0, y, z), (lerp(x0, x1, .25), y, z-d*.75), (lerp(x0, x1, .5), y, z-d), (lerp(x0, x1, .75), y, z-d*.75), (x1, y, z)], [.05]*5, vine, 10)
    cap = mat('cap', '#f04a3e', .35, .3, .4); stem = mat('stem', '#fff3dc', .7, .3); dot = mat('dot', '#ffffff', .6)
    for x, y, s in [(-2.0, .2, .34), (-2.45, -.3, .22), (2.3, .3, .3), (2.75, -.1, .2), (-1.9, 3, .3)]:
        tube('stem', [(x, y, -.05), (x, y, s*.8), (x, y, s*1.4)], [s*.32, s*.25, s*.28], stem, 18); c = ball('cap', (x, y, s*1.35), (s, s, s*.7), cap, 40)
        for q in c.data.vertices: q.co.z = max(q.co.z, -.12)
        for k in range(8): a = k*.8; u = .35+.35*(k % 2); ball('dot', (x+math.cos(a)*s*u, y+math.sin(a)*s*u, s*1.35+s*.68*math.sqrt(1-u*u)), (s*.13, s*.13, s*.06), dot, 14)

def desert():
    base('#8fd4f5', '#ffe9b4', (.7, .6, -.65), 4, (1, .9, .72), .8, '#d3eef5')
    sand = noisy(mat('sand', '#f5b65c', .95), '#e2903a', .7, .35, 40, .03)
    dune = lambda x, y: .06*math.sin(y*3.2+x*.5+fbm(x, y, .3)*3)*(1 if y < 8 else 1.5)*.5+(0 if y < 3 else (y-3)*.03)+max(0, min(1, (y-5)/9))*1.1*(math.sin(x*.28+y*.13)+fbm(x, y, .09))+max(0, abs(x)-3)*.05
    land(dune, sand)
    py = bumpy(noisy(mat('stone', '#f0c57a', .9), '#d89b4c', 1, .4, 6, .15), 3, .3)
    for x, y, s in [(-6.5, 26, 6.5), (6.8, 33, 8.5), (.8, 46, 7)]:
        n = 14
        for k in range(n):
            a = s*(1-k/n); z = k/n*s*1.05-.6; h = s*1.05/n; v = [(x+sx*a*.72, y+sy*a*.72, z+dz*h) for dz in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; obj('step', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], py, False)
    cac = mat('cactus', '#3f9d57', .6, .2); fl = mat('flower', '#ff5fa2', .4, .3); thorn = mat('thorn', '#fff6d8', .5)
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
    cactus(-2.9, 1.3, 1.25); cactus(3.2, 2.2, 1.1); cactus(-5.2, 3.6, 1.2); cactus(5.6, 1.4, 1.3); cactus(2.0, 8.5, 1.1)
    st = noisy(mat('rock', '#c9743c', .9), '#9a4f28', 1.4, .6, 8, .1)
    for i, (x, y, r) in enumerate([(-2.1, 1.9, .35), (-3.8, .4, .42), (2.4, 1.0, .3), (4.2, .5, .5), (-7, 9, 1.6), (7.5, 11, 2)]): rock((x, y, dune(x, y)), r, st, .75, i+11)
    for p, s, k in [((-8, 50, 17), 2.4, 5), ((7, 52, 15), 2, 6)]: cloud(p, s, k)

def frost():
    base('#7cc4f5', '#e9f8ff', (.55, .7, -.7), 3, (1, .95, .88), .85)
    snow = noisy(mat('snow', '#ffffff', .6, .5), '#dcefff', .6, .25, 30, .03); hill = lambda x, y: .16*fbm(x, y, .3)+max(0, abs(x)-2.8)*.14+max(0, y-14)*.02; land(hill, snow)
    mt = noisy(mat('mount', '#7fa3c7', .85), '#5b82ad', .25, .6, 1.2, .5); cap = mat('capsnow', '#ffffff', .6, .4)
    for x, y, r, h in [(-9, 44, 9, 12), (3, 54, 11, 15), (13, 46, 9, 11), (-2, 62, 10, 11)]:
        for m, lo in ((mt, 0), (cap, .52)):
            v = []; f = []; n = 72; K = 40
            for k in range(K+1):
                t = lerp(lo, 1, k/K)
                for j in range(n): a = 2*math.pi*j/n; q = Vector((math.cos(a), math.sin(a), t*2)); rr = r*(1-t)**.9*(1+.3*noise.noise(q*1.6+Vector((x, 0, 0)))+.12*noise.noise(q*5))+(.12 if lo else 0); zz = t*h+(0 if not lo else (.9*noise.noise(q*3) if k == 0 else .1)); v.append((x+math.cos(a)*rr, y+math.sin(a)*rr, zz-.5))
            for k in range(K):
                for j in range(n): f.append((k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j))
            obj('mt', v, f, m)
    pine = noisy(mat('pine', '#2b7a63', .8), '#1d5a4e', 3, .6, 20, .06); bark = mat('bark', '#6a4a35', .9)
    def tree(x, y, s):
        z = hill(x, y); tube('tk', [(x, y, z-.1), (x, y, z+.8*s)], [.13*s, .1*s], bark)
        for k in range(5):
            z0 = z+(.45+k*.52)*s; r = (1.0-k*.17)*s
            for m, dz, q in ((pine, 0, 1), (snow, .075*s, .93)):
                v = []; n = 64
                for j in range(n): a = 2*math.pi*j/n; w = r*q*(1+.13*math.cos(a*9+k)+.04*math.sin(a*23)); v.append((x+math.cos(a)*w, y+math.sin(a)*w, z0-.1*s*math.cos(a*9+k)+dz))
                for j in range(n): a = 2*math.pi*j/n; v.append((x+math.cos(a)*r*.52*q, y+math.sin(a)*r*.52*q, z0+.36*s+dz))
                v += [(x, y, z0+.86*s+dz)]; f = [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)]+[(n+j, n+(j+1) % n, 2*n) for j in range(n)]; obj('tier', v, f, m)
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
    base('#c88fd6', '#ffd3c2', (.5, .75, -.45), 3, (1, .72, .58), .75)
    soil = noisy(mat('soil', '#6d6aa8', .95), '#4d4a86', 1, .5, 14, .06); g = lambda x, y: .1*fbm(x, y, .4)+max(0, abs(x)-2.5)*.1+max(0, min(1, (y-6)/12))*2.0; o = land(g, soil)
    path = lambda y: 1.0*math.sin(y*.22+.4)*min(1, max(0, y)/6); grass(o, 24000, .19, None, blade_mat('#3f3f86', '#8f8fd8'), lambda c: 0 if c.y > 14 or abs(c.x-path(c.y)) < .75+.04*max(0, -c.y) else 1)
    slab = noisy(mat('slab', '#b9a9c9', .85), '#8f82ab', 2, .5, 10, .06)
    for k in range(60):
        y = -5.6+k*.36; x = path(y)+(-.36 if k % 2 else .36)+R.uniform(-.06, .06); ball('slab', (x, y, g(x, y)+.0), (.36, .26, .06), slab, 28, (0, 0, R.random()))
    st = bumpy(noisy(mat('wall', '#9a8fc2', .9), '#7a70a8', 1.2, .3, 8, .05), 3.2, .45); roof = noisy(mat('roof', '#4b3fa8', .6, 0, .1), '#372c86', 5, .4, 9, .05); glow = mat('glow', '#ffd46a', .5, emit=2.6); gold = mat('gold', '#ffcf4a', .25, metal=1)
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
    ball('moon', (-9.5, 60, 24), 3.4, noisy(mat('moon', '#fff6dc', .9, emit=.75), '#f3dcb8', .5, 0), 64)
    bark = mat('bark', '#3c2f5e', .9); G = [green('#5a4bb5'), green('#7a5fd0'), green('#4a3f9a')]
    for x, y, s in [(-3.3, 2.6, 1), (3.5, 3, 1.05), (-6, 6, 1.4), (6.4, 6.5, 1.5)]:
        tube('t', [(x, y, -.1), (x+.1, y, 1*s), (x-.05, y, 2*s)], [.22*s, .14*s, .1*s], bark)
        for k in range(16): a = R.uniform(0, 6.3); u = R.random(); rock((x+math.cos(a)*u*.95*s, y+math.sin(a)*u*.6*s, (2.1+R.uniform(0, 1.2)*(1-u*.6))*s), .48*s, G[k % 3], .85, k)
    iron = mat('iron', '#2a2348', .4, metal=.6)
    for x, y in [(-1.95, 1.2), (2.1, 1.6), (-1.5, 6.5), (2.5, 7)]:
        z = g(x, y); tube('post', [(x, y, z-.1), (x, y, z+1.25)], [.06, .045], iron, 14, 3); ball('lamp', (x, y, z+1.42), (.15, .15, .19), glow, 24); ball('lt', (x, y, z+1.6), (.19, .19, .07), iron, 24); L = bpy.data.lights.new('p', 'POINT'); L.energy = 28; L.color = (1, .72, .32); L.shadow_soft_size = .15; q = bpy.data.objects.new('p', L); q.location = (x, y-.35, z+1.4); bpy.context.collection.objects.link(q)
    for p, s, k in [((8, 60, 17), 2.4, 8), ((-3, 66, 13), 2.4, 9)]: cloud(p, s, k, '#ffd9e0')

def galaxy():
    base('#8f86f0', '#f1d9ff', (.6, .65, -.6), 3.6, (1, .92, .95), .8)
    holes = [(-3.2, 1.2, .75), (3.3, .6, .85), (-1.6, 5.5, .9), (2.2, 5, .8), (-5.6, 5, 1.4), (6.2, 6, 1.6), (.3, 9.5, 1.2), (1.7, -4.3, .42), (-1.9, -3.4, .5)]
    def g(x, y):
        z = .14*fbm(x, y, .35)+max(0, abs(x)-3)*.07
        for a, b, r in holes:
            d = math.hypot(x-a, y-b)/r
            if d < 1.5: z += r*(.38*(d*d-1) if d < 1 else 0)+r*.17*math.exp(-((d-1)*5)**2)
        return z
    land(g, noisy(mat('moon', '#b9a8ee', .95), '#9484d6', .9, .5, 16, .06), 420)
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
    gl = mat('st', '#fffbe0', .5, emit=2.2)
    for k in range(70): ball('s', (R.uniform(-26, 26), 70, R.uniform(8, 42)), R.choice([.07, .1, .15]), gl, 10)
    cr = [mat('c1', '#5fe0ff', .08, .2, .6, emit=.25), mat('c2', '#ff7ad9', .08, .2, .6, emit=.25), mat('c3', '#a5ff8a', .08, .2, .6, emit=.2)]
    for i, (x, y, s) in enumerate([(-2.3, 2.4, 1.1), (2.4, 2.2, 1.0), (-4.4, 3, 1.5), (4.8, 2.8, 1.5), (-3, 9, 1.6), (4, 10, 1.7)]):
        for k in range(6):
            a = k*1.05; h = s*R.uniform(.5, 1.1); r = .13*s; dx = math.cos(a)*.24*s; dy = math.sin(a)*.24*s; z = g(x, y); tl = .55; v = [(x+dx+math.cos(j*math.pi/3)*r, y+dy+math.sin(j*math.pi/3)*r, z-.15) for j in range(6)]+[(x+dx*(1+tl*2)+math.cos(j*math.pi/3)*r*1.1, y+dy*(1+tl*2)+math.sin(j*math.pi/3)*r*1.1, z+h*.8) for j in range(6)]+[(x+dx*(1.3+tl*2), y+dy*(1.3+tl*2), z+h*1.08)]
            obj('cr', v, [(j, (j+1) % 6, 6+(j+1) % 6, 6+j) for j in range(6)]+[(6+j, 6+(j+1) % 6, 12) for j in range(6)], cr[i % 3], False)

if __name__ == '__main__':
    import time
    os.makedirs(OUT, exist_ok=True)
    for i in IDS:
        # 0-5: the places. 10-15: their ground from above, for the snake game. 20-25: a rock for each.
        # 30-35: the places in a tall shape for phones, with the ground starting near the middle. 40: the cauldron.
        t = time.time(); w = i % 10; R.seed(4+w); sc = bpy.context.scene; name = f'{"wbrpc"[i//10]}{w}'
        if i < 20 or 30 <= i < 36: [beach, jungle, desert, frost, castle, galaxy][w]()
        if 10 <= i < 20:
            for o in list(bpy.data.objects):
                if o.type == 'MESH' and o.name.split('.')[0] in ('st', 'shell', 'slab'): bpy.data.objects.remove(o)
            c = bpy.context.scene.camera; c.data.type = 'ORTHO'; c.data.ortho_scale = 4.6; c.location = (0, -2.9, 6); c.rotation_euler = (0, 0, 0)
        if 30 <= i < 36:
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
        if 20 <= i < 26:
            base('#cfe8ff', '#ffffff', (.45, .5, -.9), 3.4); bpy.context.scene.render.film_transparent = True; a, b = [('#c9b397', '#93806c'), ('#8f9a7a', '#5d7d3c'), ('#c9743c', '#9a4f28'), ('#dff4ff', '#9fd0ee'), ('#8d80bd', '#5f5394'), ('#b9a8ee', '#7f6cc4')][w]
            rock((0, 0, 0), 1, noisy(mat('rock', a, .85), b, 1.6, .7, 5, .16), .85, w+3); c = bpy.context.scene.camera; c.data.lens = 60; c.location = (0, -4.2, 4.2); c.rotation_euler = (math.radians(45), 0, 0)
        bpy.context.scene.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True); print('done', name, round(time.time()-t, 1), flush=True)
