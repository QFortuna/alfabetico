# Scena 3D: «Il conto», versione 2 (la supercar non parte). Officina, tardo pomeriggio di novembre.
# Persone vere dalla foto del corso: persona 1 (la tecnica, donna con la polo a righe), persona 2 (il responsabile, uomo con gli occhiali).
# Base: claude/scheletro_blender_scelga_lei.py. Coordinate: x verso est, y verso nord, z su.
# La supercar sta al centro, muso a ovest (x negativo), motore dietro (x positivo) con il cofano motore aperto.
# Uso: python3 scena_blender.py -- cartella_di_uscita
import bpy, math, sys
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '.'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.world = bpy.data.worlds.new('w'); sc.world.color = (.92, .92, .92)
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.render_aa = '16'
sc.view_settings.view_transform = 'Standard'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = False
sh.show_object_outline = True; sh.object_outline_color = (0, 0, 0); sh.show_cavity = True; sh.cavity_type = 'BOTH'

# --- PERSONE (dalla foto): tecnica = persona_1.png, magenta; responsabile = persona_2.png, blu
CAST = dict(
    tecnica=dict(h=1.64, sh=0.92, hp=1.00, th=0.90, col=(1.0, .15, .80), hair=(.88, .88, .82)),       # magenta, caschetto chiaro
    responsabile=dict(h=1.74, sh=1.00, hp=0.95, th=0.85, col=(.15, .35, .90), hair=(.62, .62, .62)),  # blu, capelli grigi
)
COL = dict(floor=(.5, .5, .5), wall=(.86, .86, .84), dark=(.18, .18, .18), white=(1, 1, 1), skin=(.98, .72, .55),
    marrone=(.60, .40, .22), beige=(.85, .75, .55), rosa=(1, .75, .80), verdino=(.70, .90, .60), celeste=(.75, .88, 1),
    luce=(1, 1, .6), post=(.35, .35, .35), rosso=(.9, .05, .05), arancio=(1, .55, .1), cella=(.62, .62, .62))
mat = {}
for k, c in COL.items():
    m = bpy.data.materials.new(k); m.diffuse_color = (*c, 1); mat[k] = m
for n, c in CAST.items():
    m = bpy.data.materials.new(n); m.diffuse_color = (*c['col'], 1); mat[n] = m
    m = bpy.data.materials.new(n + '_hair'); m.diffuse_color = (*c['hair'], 1); mat[n + '_hair'] = m

def add(o, m, col=None):
    o.data.materials.append(m)
    if col is not None: col.append(o)
    return o
def box(w, d, h, m, x, y, z, rz=0., col=None, rx=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object
    o.scale = (w, d, h); o.rotation_euler = (rx, 0, rz); return add(o, m, col)
def cyl(r, h, m, x, y, z, col=None, rot=(0, 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=(x, y, z), rotation=rot); return add(bpy.context.object, m, col)
def sphere(r, m, loc, col=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=loc); o = bpy.context.object
    for p in o.data.polygons: p.use_smooth = True
    return add(o, m, col)
def limb(a, b, r, m, col=None, cap=True):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=r, depth=d.length, location=(a + b) / 2); o = bpy.context.object
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); add(o, m, col)
    if cap: sphere(r, m, b, col)

STAND = dict(pelvis=(0, 0, 1.0), neck=(0, 0, 1.5), head=(.02, 0, 1.68), sL=(0, -.2, 1.45), sR=(0, .2, 1.45),
    hipL=(0, -.1, .95), hipR=(0, .1, .95), kL=(.02, -.1, .5), kR=(.02, .1, .5), fL=(.05, -.1, .05), fR=(.05, .1, .05),
    eL=(0, -.24, 1.17), hL=(.03, -.25, .9), eR=(0, .24, 1.17), hR=(.03, .25, .9))

def fig(nome, o, F, P=None, col=None, gaze=None):
    c = CAST[nome]; P = P or STAND; body = mat[nome]; hair = mat[nome + '_hair']
    o, F = Vector(o), Vector((*F[:2], 0)).normalized(); S = F.cross(Vector((0, 0, 1))); up = Vector((0, 0, 1))
    rh = .11 * (c['h'] / 1.82) ** .4
    k = (c['h'] - .03 - 1.045 * rh) / 1.68
    th = k * c['th']
    def w(key): return c['hp'] if key[0] in 'pkf' or key.startswith('hip') else c['sh']
    q = {key: o + F * v[0] * k + S * v[1] * k * w(key) + up * v[2] * k for key, v in P.items() if not key.startswith('G')}
    q.update({key[1:]: Vector(v) for key, v in P.items() if key.startswith('G')})
    limb(q['pelvis'], q['neck'], .16 * th, body, col)
    g = Vector(gaze).normalized() if gaze else F
    H = q['head']
    sphere(rh, mat['skin'], H, col)
    sphere(rh * 1.06, hair, H + up * .03 * k - g * .03, col)
    limb(H + g * rh * .82, H + g * rh * 1.18, .02, mat['skin'], col)              # naso: dice dove guarda
    for a, b, r in (('sL', 'eL', .05), ('eL', 'hL', .042), ('sR', 'eR', .05), ('eR', 'hR', .042), ('sL', 'sR', .06),
                    ('hipL', 'kL', .07), ('kL', 'fL', .06), ('hipR', 'kR', .07), ('kR', 'fR', .06)):
        limb(q[a], q[b], r * th, body, col)
    for s in 'LR': sphere(.045 * k, mat['skin'], q['h' + s], col)
    for f in ('fL', 'fR'): box(.24 * k, .1 * k, .07 * k, mat['dark'], *(q[f] + F * .07 * k + up * (-.015 * k)), rz=math.atan2(F.y, F.x), col=col)
    q['g'] = g; q['rh'] = rh
    return q
def tecnica(o, F, P=None, col=None, gaze=None): return fig('tecnica', o, F, P, col, gaze)             # magenta, 1,64 m
def responsabile(o, F, P=None, col=None, gaze=None):                                                  # blu, 1,74 m, occhiali
    q = fig('responsabile', o, F, P, col, gaze)
    H, g = q['head'], q['g']; S = g.cross(Vector((0, 0, 1))).normalized()
    for s in (-1, 1): cyl(.022, .008, mat['celeste'], *(H + g * q['rh'] * .95 + S * s * .035), col=col,
                          rot=(math.pi / 2, 0, math.atan2(g.y, g.x) + math.pi / 2), v=16)
    return q

def G(o, F, fwd, side, z):              # punto globale davanti (fwd), a destra (side, + = destra) e in alto (z) rispetto a una persona
    o, F = Vector(o), Vector((*F[:2], 0)).normalized(); S = F.cross(Vector((0, 0, 1)))
    return tuple(o + F * fwd + S * side + Vector((0, 0, z)))


# ================= OFFICINA: 9 m × 6,4 m =================
# Ancore: la supercar al centro con il cofano motore aperto (dietro, a est); il carrello della diagnosi con il portatile e il cavo
# fino all'auto; l'orologio grande sulla parete nord, sopra il banco da lavoro. La porta è sulla parete nord, a ovest.
box(9.0, 6.4, .02, mat['floor'], 0, 0, -.01)                                         # pavimento in resina, segni di gomme
box(9.0, .1, 3.2, mat['wall'], 0, 3.2, 1.6)                                          # parete nord
box(.1, 6.4, 3.2, mat['wall'], 4.5, 0, 1.6); box(.1, 6.4, 3.2, mat['wall'], -4.5, 0, 1.6)
box(1.0, .06, 2.1, mat['post'], -.4, 3.14, 1.05)                                     # porta d'acciaio
cyl(.12, .07, mat['celeste'], -.4, 3.12, 1.55, rot=(math.pi / 2, 0, 0), v=24)       # oblò
box(3.0, .7, .05, mat['marrone'], 1.6, 2.8, .9)                                       # banco da lavoro
for x in (.2, 3.0): box(.05, .6, .88, mat['post'], x, 2.8, .44)
for k, x in enumerate((.6, 1.1, 1.7, 2.3)): box(.3, .21, .01, mat['white'], x, 2.7 - .05 * (k % 2), .935, rz=.3 * k)   # manuali e fogli aperti
for x in (1.4, 2.6, 2.75): cyl(.04, .09, mat['white'], x, 2.95, .97)                 # tazzine di caffè vuote
cyl(.38, .05, mat['white'], 1.6, 3.12, 2.25, rot=(math.pi / 2, 0, 0), v=40)           # orologio grande
cyl(.4, .04, mat['dark'], 1.6, 3.15, 2.25, rot=(math.pi / 2, 0, 0), v=40)
limb((1.6, 3.08, 2.25), (1.6, 3.08, 2.5), .012, mat['dark'], cap=False)              # lancette
limb((1.6, 3.08, 2.25), (1.78, 3.08, 2.18), .015, mat['dark'], cap=False)
for x in (-1.5, 0, 1.5): box(1.2, .25, .06, mat['luce'], x, 0, 3.15)                 # plafoniere
# --- la supercar: muso a ovest, motore dietro con il cofano alzato
box(4.5, 1.95, .5, mat['arancio'], 0, 0, .55)                                          # scocca
box(1.8, 1.6, .4, mat['arancio'], -.3, 0, 1.0); box(1.6, 1.5, .32, mat['celeste'], -.35, 0, 1.02)   # abitacolo e vetri
box(1.3, 1.5, .25, mat['dark'], 1.35, 0, .9)                                           # vano motore aperto (nero)
box(.45, .9, .3, mat['post'], 1.2, 0, 1.0)                                             # il motore
cyl(.07, .25, mat['beige'], 1.62, -.42, .98, rot=(0, math.pi / 2, 0), v=16)            # il motorino d'avviamento (il punto giusto)
box(1.25, 1.5, .04, mat['arancio'], 2.0, 0, 1.55, rx=0, rz=0).rotation_euler = (0, math.radians(-70), 0)   # cofano motore alzato
for wx in (-1.45, 1.4):
    for wy in (-.95, .95): cyl(.36, .3, mat['dark'], wx, wy, .36, rot=(math.pi / 2, 0, 0))
for wy in (-.35, .35): cyl(.06, .2, mat['post'], 2.32, wy, .42, rot=(0, math.pi / 2, 0), v=16)   # scarichi, verso est
# --- carrello della diagnosi con portatile, cavo fino all'auto
box(.6, .45, .05, mat['post'], .2, -1.9, .85); box(.05, .4, .85, mat['post'], .2, -1.9, .42)
box(.36, .25, .02, mat['dark'], .2, -1.9, .89); box(.36, .02, .24, mat['dark'], .2, -1.79, 1.02, rx=math.radians(-15))   # portatile
limb((.35, -1.75, .87), (.6, -1.0, .3), .012, mat['dark'], cap=False); limb((.6, -1.0, .3), (.9, -.98, .55), .012, mat['dark'], cap=False)

ETICHETTE = [('SUPERCAR', (-1.4, .0)), ('MOTORE', (1.2, .35)), ('PORTA', (-.4, 2.75)), ('BANCO', (1.6, 2.45)), ('OROLOGIO', (1.6, 3.0)),
             ('PORTATILE', (-.4, -2.05)), ('SCARICHI', (2.9, .7)), ('TECNICA', (-.4, 1.75)), ('RESPONSABILE', (1.2, -2.45))]

def martello(h, verso, col):             # martello da meccanico: manico marrone, testa grigio scuro
    h, v = Vector(h), Vector(verso).normalized(); s = v.cross(Vector((0, 0, 1))).normalized()
    limb(h - v * .05, h + v * .28, .014, mat['marrone'], col=col, cap=False)
    limb(h + v * .28 - s * .06, h + v * .28 + s * .06, .028, mat['post'], col=col, cap=False)
def cassetta(p, col):
    box(.45, .2, .2, mat['beige'], p[0], p[1], p[2], col=col); box(.3, .03, .03, mat['dark'], p[0], p[1], p[2] + .13, col=col)
def fattura(p, col, rz=0., rx=0.): return box(.21, .004, .297, mat['white'], *p, rz=rz, rx=rx, col=col)
def fiamme(col):                         # fiamme e fumo dagli scarichi (giallo chiaro e grigio)
    for wy in (-.35, .35):
        for k, (dx, r) in enumerate(((.25, .1), (.5, .16), (.8, .22))): sphere(r, mat['luce'] if k < 2 else mat['cella'], (2.42 + dx, wy, .45 + .04 * k), col)

def state(i, col):
    if i == 0:
        # V1: lui accanto al portatile guarda l'orologio al polso; dietro l'orologio a muro; lei entra dalla porta con la cassetta
        RO, RF = (.9, -1.75, 0), (-1, .6)
        P = dict(STAND); P.update(GeL=G(RO, RF, .12, -.22, 1.12), GhL=G(RO, RF, .3, -.02, 1.22))
        responsabile(RO, RF, P, col, gaze=Vector(G(RO, RF, .3, -.02, 1.22)) - Vector(G(RO, RF, .04, 0, 1.62)))
        TO, TF = (-.4, 2.45, 0), (.4, -1)
        P = dict(STAND); P.update(GeR=G(TO, TF, 0, .26, 1.15), GhR=G(TO, TF, .02, .27, .86))
        tecnica(TO, TF, P, col, gaze=Vector((.9, -1.75, 1.6)) - Vector(G(TO, TF, .02, 0, 1.52)))
        cassetta(G(TO, TF, .02, .27, .7), col)
    elif i == 1:
        # V2: lei china sul vano motore con lo stetoscopio sul motore; il martello nella destra, abbassato; lui dietro, braccia incrociate
        TO, TF = (1.25, -1.2, 0), (0, 1)
        P = dict(STAND); P.update(pelvis=(-.05, 0, .98), neck=(.32, 0, 1.4), head=(.42, 0, 1.52),
                                  sL=(.3, -.2, 1.36), sR=(.3, .2, 1.36), GeL=(1.08, -.75, 1.12), GhL=(1.1, -.45, 1.05), GeR=(1.5, -1.0, .95), GhR=(1.55, -1.05, .72))
        q = tecnica(TO, TF, P, col, gaze=Vector((1.2, -.2, 1.0)) - Vector((1.25, -.78, 1.38)))
        for s in (-1, 1): limb(q['head'] + Vector((s * .1, 0, 0)), (1.18, -.6, 1.15), .007, mat['dark'], col=col, cap=False)   # stetoscopio
        limb((1.18, -.6, 1.15), (1.15, -.38, 1.08), .007, mat['dark'], col=col, cap=False); cyl(.03, .02, mat['white'], 1.15, -.38, 1.08, col=col)
        martello((1.55, -1.05, .72), (0, 0, -1), col)
        RO, RF = (-.2, -1.9, 0), (.8, .5)
        P = dict(STAND); P.update(GeL=G(RO, RF, .15, -.2, 1.08), GhL=G(RO, RF, .28, .08, 1.18), GeR=G(RO, RF, .15, .2, 1.08), GhR=G(RO, RF, .28, -.08, 1.15))
        responsabile(RO, RF, P, col, gaze=Vector((1.25, -1.1, 1.3)) - Vector(G(RO, RF, .04, 0, 1.62)))
    elif i == 2:
        # V3: un solo colpo sul motorino: il motore ruggisce, fiamme dagli scarichi; lui salta indietro; lei calma porge la fattura
        TO, TF = (1.95, -1.2, 0), (-1, -.55)
        P = dict(STAND); P.update(GeR=G(TO, TF, 0, .25, 1.12), GhR=G(TO, TF, .05, .27, .85), GeL=G(TO, TF, .25, -.2, 1.15), GhL=(1.45, -1.5, 1.25))
        tecnica(TO, TF, P, col, gaze=Vector((.6, -1.9, 1.55)) - Vector((1.93, -1.2, 1.52)))
        martello(G(TO, TF, .05, .27, .85), (0, 0, -1), col)
        fattura((1.4, -1.48, 1.3), col, rz=math.radians(40))
        RO, RF = (.6, -2.0, 0), (.9, .6)
        P = dict(STAND); P.update(pelvis=(-.12, 0, .95), neck=(-.25, 0, 1.45), head=(-.27, 0, 1.63),
                                  GeL=G(RO, RF, -.1, -.35, 1.5), GhL=G(RO, RF, .05, -.4, 1.8), GeR=G(RO, RF, -.1, .35, 1.5), GhR=G(RO, RF, .05, .4, 1.8))
        responsabile(RO, RF, P, col, gaze=Vector((2.6, 0, .6)) - Vector((.45, -2.1, 1.6)))     # mani in alto, guarda gli scarichi
        fiamme(col)
    else:
        # V4: lei accanto al vano motore, di fronte alla camera, china; con l'indice destro tocca il motorino; il martello appeso alla cintura
        TO, TF = (1.65, -1.05, 0), (0, 1)
        P = dict(STAND); P.update(pelvis=(-.03, 0, .98), neck=(.18, 0, 1.45), head=(.24, 0, 1.6), sL=(.16, -.2, 1.4), sR=(.16, .2, 1.4),
                                  GeR=(1.82, -.82, 1.12), GhR=(1.64, -.48, 1.0), GeL=(1.95, -.85, 1.1), GhL=(2.05, -.78, .92))
        tecnica(TO, TF, P, col, gaze=Vector((1.05, -1.1, 1.6)) - Vector((1.65, -.85, 1.55)))
        box(.36, .26, .06, mat['dark'], 1.65, -1.07, .95, col=col)                       # cintura porta attrezzi
        martello((1.82, -1.15, .92), (0, 0, -1), col)                                     # il martello appeso alla cintura
        RO, RF = (.95, -1.2, 0), (.35, 1)                                                # lui accanto a lei, sullo stesso lato del vano
        P = dict(STAND); P.update(pelvis=(-.02, 0, .98), neck=(.12, 0, 1.47), head=(.17, 0, 1.63),
                                  GeL=G(RO, RF, .1, -.25, 1.05), GhL=G(RO, RF, .28, -.12, 1.12), GeR=G(RO, RF, .1, .25, 1.05), GhR=G(RO, RF, .28, .12, 1.12))
        q = responsabile(RO, RF, P, col, gaze=Vector((1.62, -.42, .98)) - Vector((1.1, -1.05, 1.6)))   # guarda il dito di lei sul motorino
        p = (q['hL'] + q['hR']) / 2 + Vector((0, 0, .05)); fattura(p, col, rz=math.atan2(RF[1], RF[0]) - math.pi / 2, rx=1.1)
        for wy in (-.35, .35): sphere(.14, mat['cella'], (2.6, wy, .5), col)              # un filo di fumo: il motore va

CAMS = [((-3.6, -2.9, 1.25), (1.2, .6, 1.1), 44),          # 1 dall'angolo sud-ovest, larga: il muso in primo piano, lui al portatile, l'orologio a muro, lei alla porta
        ((1.0, 1.55, 1.5), (1.3, -1.05, 1.15), 40),       # 2 dall'altro lato dell'auto, sopra il vano motore: lei di fronte, china con lo stetoscopio; dietro di lei lui a braccia incrociate
        ((4.1, -2.7, .95), (1.2, -.6, .95), 46),            # 3 bassa da dietro l'auto: fiamme verso la camera, lui salta indietro, lei calma con la fattura
        ((-.1, 1.7, 2.3), (1.35, -1.15, .95), 44)]        # 4 dall alto, dal lato nord-ovest sopra il tetto: in primo piano il motore e il motorino; lei di fronte, china, il dito sul motorino; dietro lui legge la fattura
def parete_sud():
    box(9.0, .1, 3.2, mat['wall'], 0, -3.2, 1.6)
camd = bpy.data.cameras.new('cam'); camd.sensor_fit = 'VERTICAL'; camd.clip_start = .03
parete_sud()
cam = bpy.data.objects.new('cam', camd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 477; sc.render.image_settings.file_format = 'PNG'
for i, (p, t, f) in enumerate(CAMS):
    col = []; state(i, col)
    cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y')
    camd.angle = math.radians(f); sc.render.filepath = f'{OUT}/v{i + 1}.png'; bpy.ops.render.render(write_still=True)
    for o in col: bpy.data.objects.remove(o, do_unlink=True)
from PIL import Image
page = Image.new('RGB', (1080, 1920), 'white')
for i in range(4): page.paste(Image.open(f'{OUT}/v{i + 1}.png').convert('RGB'), (0, i * 481))
page.save(f'{OUT}/scheletro.png'); page.save(f'{OUT}/scheletro_il_conto_2.webp', 'WEBP', quality=90)
print('fatto')
