"""Render the monkeys for Sssid's Fart Back with Blender's Cycles.  pip install bpy pillow
usage: python tools/monkeys.py OUT_DIR SIZE SAMPLES [index ...]   then   python tools/monkeys.py pack OUT_DIR
0 to 2 are monkeys hanging by one hand, 3 is the king. Each has three faces: idle, laugh and wow (hit). The letter is drawn by the game."""
import sys, os, math
if sys.argv[1] == 'pack':
    from PIL import Image
    I = [[Image.open(f'{sys.argv[2]}/{i}-{p}.png').convert('RGBA').resize((300, 360), Image.LANCZOS) for p in ('idle', 'laugh', 'wow')] for i in range(4)]
    s = Image.new('RGBA', (900, 1590)); s.paste(Image.open(f'{sys.argv[2]}/branch.png').convert('RGBA').resize((900, 150), Image.LANCZOS), (0, 1440)); [s.paste(im, (x*300, y*360)) for y, r in enumerate(I) for x, im in enumerate(r)]
    s.save(os.path.join(os.path.dirname(__file__), '../img/k0.webp'), quality=84, method=6); sys.exit()
sys.path.insert(0, os.path.dirname(__file__)); import bpy, monsters as K
from mathutils import Vector
mat, ball, tube, lin = K.mat, K.ball, K.tube, K.lin
#        fur        face       hair length
LOOK = [('#7a4526', '#f2bd8c', .13), ('#e08a2b', '#ffdcb0', .17), ('#6f7888', '#f0b8a8', .12), ('#2c2d38', '#8d8078', .16)]

def furry(objs, col, long, bald):
    m = bpy.data.materials.new('hair'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .5; b.inputs['Sheen Weight'].default_value = .4
    h = t.nodes.new('ShaderNodeHairInfo'); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; hs = t.nodes.new('ShaderNodeHueSaturation'); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .7; mr.inputs['To Max'].default_value = 1.4
    mx.inputs['A'].default_value = [c*.4 for c in lin(col)[:3]]+[1]; mx.inputs['B'].default_value = lin(col); t.links.new(h.outputs['Intercept'], mx.inputs['Factor']); t.links.new(h.outputs['Random'], mr.inputs['Value']); t.links.new(mr.outputs[0], hs.inputs['Value']); t.links.new(mx.outputs['Result'], hs.inputs['Color']); t.links.new(hs.outputs[0], b.inputs['Base Color'])
    bpy.context.view_layer.update()
    for o, n in objs:
        o.data.materials.append(m); vg = o.vertex_groups.new(name='d')
        for q in o.data.vertices:
            w = o.matrix_world @ q.co; vg.add([q.index], 0 if any(w.y < c[1]+.1 and math.hypot((w.x-c[0])/r[0], (w.z-c[2])/r[2]) < 1 for c, r in bald) else 1, 'REPLACE')
        bpy.context.view_layer.objects.active = o; ps = o.modifiers.new('fur', 'PARTICLE_SYSTEM').particle_system; s = ps.settings; s.type = 'HAIR'; s.count = n; s.hair_length = long; s.hair_step = 4; s.child_type = 'INTERPOLATED'; s.rendered_child_count = 12; s.child_percent = 1
        s.use_advanced_hair = True; s.normal_factor = .012; s.object_align_factor = (0, -.003, -.014); s.factor_random = .006; s.clump_factor = .3; s.roughness_2 = .03; s.roughness_endpoint = .03; s.root_radius = .55; s.tip_radius = .08; s.radius_scale = .011; s.material = len(o.data.materials); s.child_length = 1; ps.vertex_group_density = 'd'

def monkey(i, pose):
    A, F, L = LOOK[i]; king = i == 3; fur = mat('fur', A, .6, .1); face = mat('face', F, .42, .35, .25); dark = mat('dark', '#3a0d14', .5); white = mat('white', '#ffffff', .06, 0, 1); black = mat('black', '#0c0709', .05, 0, 1); tongue = mat('t', '#ff5f7c', .3, .4, .4); tooth = mat('tooth', '#fffaf0', .2, .2, .5)
    k = 1.22 if king else 1; hz = 1.86; F_ = []; bald = []
    body = ball('body', (0, .05, .84), (.5*k, .42*k, .62), fur); head = ball('head', (0, 0, hz), (.6*k, .53, .56), fur); F_ += [(body, 6000), (head, 6000)]
    # face: brows and cheeks in one soft shape, and a big muzzle
    for x in (-.2, .2): ball('brow', (x*k, -.36, hz+.09), (.27*k, .2, .27), face)
    ball('muz', (0, -.42, hz-.2), (.42*k, .27, .27), face, 64); bald += [((x*k, -.1, hz+.09), (.29*k, 1, .29)) for x in (-.2, .2)]+[((0, -.1, hz-.2), (.45*k, 1, .3))]
    ball('tum', (0, -.17, .8), (.35*k, .27*k, .46), face); bald.append(((0, .1, .8), (.35*k, 1, .46)))
    for s in (-1, 1):
        e = ball('ear', (s*.66*k, .06, hz+.04), (.2, .1, .23), fur, 40); ball('ear2', (s*.67*k, -.03, hz+.04), (.13, .05, .16), face, 32); F_.append((e, 900))
        ball('nos', (s*.06, -.685, hz-.1), (.028, .02, .02), dark, 16, (0, s*.5, 0))
    # eyes
    for s in (-1, 1):
        x = s*.19*k; r = .165 if pose != 'wow' else .2
        if pose == 'laugh': tube('shut', [(x-.13, -.55, hz+.05), (x-.07, -.585, hz+.14), (x, -.595, hz+.17), (x+.07, -.585, hz+.14), (x+.13, -.55, hz+.05)], [.02, .03, .034, .03, .02], black, 12); continue
        ball('eye', (x, -.47, hz+.12), (r, .13, r*1.08), white, 48); q = .075 if pose != 'wow' else .05; ball('pup', (x-s*.02, -.585, hz+.11), (q, .03, q*1.15), black, 32); ball('glint', (x-s*.02-.028, -.613, hz+.145), (.02, .008, .022), mat('gl', '#ffffff', .1, emit=2), 12)
        if king: tube('ang', [(x-s*.16, -.6, hz+.24), (x, -.61, hz+.28), (x+s*.17, -.55, hz+.36)], [.03, .045, .03], fur, 12)
    if pose == 'idle': tube('smile', [(-.24*k, -.6, hz-.2), (-.12*k, -.69, hz-.29), (0, -.71, hz-.315), (.12*k, -.69, hz-.29), (.24*k, -.6, hz-.2)], [.014, .022, .025, .022, .014], dark, 12)
    else:
        w, h = (.24, .15) if pose == 'laugh' else (.13, .16); ball('mouth', (0, -.63, hz-.27), (w*k, .07, h), dark, 48); ball('ton', (0, -.67, hz-.33), (w*.6*k, .045, h*.42), tongue, 32)
        if pose == 'laugh': ball('teeth', (0, -.675, hz-.175), (w*.72*k, .03, .035), tooth, 32)
    arm = [.125*k, .115*k, .11*k]
    def limb(p, r, n): F_.append((tube('arm', p, r, fur), n))
    if king:    # stands on the branch with both fists on his hips
        for s in (-1, 1): limb([(s*.5, .02, 1.3), (s*1.02, -.05, 1.0), (s*.72, -.3, .58)], [.2, .19, .17], 2600); ball('fist', (s*.68, -.36, .52), (.2, .17, .17), face); limb([(s*.28, 0, .45), (s*.42, -.1, .2), (s*.42, -.12, .06)], [.22, .2, .17], 1500); ball('foot', (s*.46, -.28, .05), (.21, .32, .1), face)
        gold = mat('gold', '#ffb81c', .2, 0, .4, .9); z = hz+.5
        tube('band', [(math.cos(a)*.36, math.sin(a)*.34, z) for a in [j*math.pi/8 for j in range(17)]], [.05]*17, gold, 12, 3)
        for j in range(8):
            a = j*math.pi/4+.39; p = (math.cos(a)*.36, math.sin(a)*.34); tube('sp', [(p[0], p[1], z), (p[0]*1.08, p[1]*1.08, z+.16), (p[0]*1.15, p[1]*1.15, z+.32)], [.11, .06, .012], gold, 12); ball('gem', (p[0]*1.16, p[1]*1.16, z+.34), .05, mat('g', ['#e5285f', '#1fb6e8'][j % 2], .08, 0, 1), 16)
    else:
        if pose == 'wow':
            for s in (-1, 1): limb([(s*.4, 0, 1.24), (s*.8, -.1, 1.36), (s*1.0, -.15, 1.86)], arm, 1700); ball('hand', (s*1.02, -.16, 1.95), (.13, .1, .15), face); [tube('fin', [(s*1.02+g*.07, -.18, 2.02), (s*1.02+g*.1, -.2, 2.17)], [.04, .03], face, 12) for g in (-1, 0, 1)]
        else:
            limb([(.38, .02, 1.24), (.86, .02, 1.75), (.62, 0, 2.62), (.34, 0, 3.0)], [arm[0], arm[1], arm[2], arm[2]], 2600); ball('hand', (.3, -.02, 3.07), (.17, .15, .13), face)
            limb([(-.4, -.02, 1.24), (-.78, -.18, .98), (-.52, -.44, .78)], arm, 1700); ball('hand', (-.47, -.5, .76), (.13, .11, .13), face)
        for s in (-1, 1): d = .16 if pose == 'wow' else 0; limb([(s*.26, 0, .42), (s*(.42+d), -.12, .16), (s*(.3+d*2), -.2, -.12)], [.15, .13, .1], 1500); ball('foot', (s*(.3+d*2), -.28, -.18), (.12, .2, .09), face, 32)
    limb([(0, .35, .45), (-.5, .5, .15), (-.95, .45, .35), (-1.0, .4, .8), (-.75, .4, .85), (-.74, .4, .62)], [.08, .075, .07, .06, .05, .04], 1500)
    furry(F_, A, L, bald)

def branch():
    import random; random.seed(3); m = mat('bark', '#6b4426', .8); t = m.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 9; tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, 3, 3)
    t.links.new(tc.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs['Vector']); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = lin('#3a2110'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].color = lin('#a06c3c'); r.color_ramp.elements[1].position = .68; b = t.nodes['Principled BSDF']; t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Base Color'])
    bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .12; t.links.new(n.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    P = [(-6.5+j, .1*math.sin(j*1.3), .07*math.sin(j*.9+1)) for j in range(14)]; tube('log', P, [.27+.03*math.sin(j*2.1) for j in range(14)], m, 32)
    L = [mat(f'lf{j}', c, .45, .3) for j, c in enumerate(('#4f9a2c', '#74bb3a', '#2f7a2a'))]
    for j in range(64):
        x = random.uniform(-6, 6); up = random.random() < .6; z = random.uniform(.24, .44) if up else random.uniform(-.38, -.22); ball('leaf', (x, random.uniform(-.35, .1), z), (.26, .03, .1), random.choice(L), 16, (random.uniform(-.6, .6), random.uniform(-1.1, 1.1), random.uniform(-.7, .7)))

if __name__ == '__main__':
    os.makedirs(K.OUT, exist_ok=True)
    if len(sys.argv) < 5 or '4' in sys.argv[4:]:
        sc = K.scene(); sc.render.resolution_x = 1350; sc.render.resolution_y = 225; c = sc.camera; c.data.type = 'ORTHO'; c.data.ortho_scale = 12; c.location = (0, -7, 0); c.rotation_euler = (math.pi/2, 0, 0); branch(); sc.render.filepath = f'{K.OUT}/branch.png'; bpy.ops.render.render(write_still=True)
    for i in [int(a) for a in sys.argv[4:] if a != '4'] or (range(4) if len(sys.argv) < 5 else []):
        for pose in ('idle', 'laugh', 'wow'):
            sc = K.scene(); sc.render.resolution_x = K.SIZE; sc.render.resolution_y = int(K.SIZE*1.2); c = sc.camera; c.data.type = 'ORTHO'; c.data.ortho_scale = 3.75; c.data.sensor_fit = 'AUTO'
            c.location = (0, -7, 1.42); c.rotation_euler = (math.pi/2, 0, 0); monkey(i, pose); sc.render.filepath = f'{K.OUT}/{i}-{pose}.png'; bpy.ops.render.render(write_still=True); print('done', i, pose, flush=True)
