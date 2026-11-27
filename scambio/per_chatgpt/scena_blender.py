# Scena 3D: «Il conto». Sala di controllo di un banco prova per supercar, tardo pomeriggio di novembre.
# Persone vere dalla foto del corso: persona 1 (la tecnica, donna con la polo a righe), persona 2 (il responsabile, uomo con gli occhiali).
# Base: claude/scheletro_blender_scelga_lei.py. Coordinate: x verso est, y da sud (sala) a nord (cella del banco prova), z su.
# Il vetro sta a y = 0: a sud la sala di controllo, a nord la cella con la supercar sui rulli.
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

# ================= SALA DI CONTROLLO: 5,0 m × 3,2 m, a sud del vetro =================
# Ancore: il vetro grande con la supercar dietro (parete nord); il contagiri rotondo sul banco (davanti al vetro, a est);
# la porta d'acciaio con l'oblò (parete ovest).
box(5.0, 3.2, .02, mat['floor'], 0, -1.6, -.01)                                     # pavimento in resina grigia
box(.1, 3.2, 2.8, mat['wall'], 2.5, -1.6, 1.4)                                      # parete est: quadro elettrico
box(.08, .6, .9, mat['post'], 2.44, -2.2, 1.5)
# parete ovest con la porta d'acciaio (y da -2,5 a -1,6)
box(.1, .7, 2.8, mat['wall'], -2.5, -2.85, 1.4)
box(.1, 1.6, 2.8, mat['wall'], -2.5, -.8, 1.4)
box(.1, .9, .7, mat['wall'], -2.5, -2.05, 2.45)
box(.06, .9, 2.1, mat['post'], -2.5, -2.05, 1.05)                                   # porta chiusa
cyl(.13, .07, mat['celeste'], -2.5, -2.05, 1.55, rot=(0, math.pi / 2, 0), v=24)     # oblò
# parete del vetro (nord, y = 0): muretto, vetro grande, montanti, fascia sopra
box(5.0, .15, .9, mat['post'], 0, 0, .45)
box(4.8, .06, .05, mat['dark'], 0, 0, .92); box(4.8, .06, .05, mat['dark'], 0, 0, 2.44)   # telaio del vetro: il vetro non si disegna, così si vede la cella
for x in (-2.45, -.8, .8, 2.45): box(.07, .08, 1.6, mat['dark'], x, 0, 1.68)
box(5.0, .15, .35, mat['wall'], 0, 0, 2.62)
# banco di comando lungo il vetro: piano marrone, fronte grigio
box(4.6, .75, .05, mat['marrone'], 0, -.45, .8)
box(4.6, .05, .78, mat['post'], 0, -.8, .39)
box(.42, .05, .26, mat['dark'], -1.45, -.2, 1.0, rx=math.radians(-12))              # due monitor del banco
box(.42, .05, .26, mat['dark'], -.9, -.2, 1.0, rx=math.radians(-12))
box(.45, .16, .02, mat['dark'], -1.15, -.55, .84)                                    # tastiera
# il contagiri: strumento rotondo grande su un supporto, quadrante verso sud (verso chi sta al banco)
GX, GY, GZ = .6, -.32, 1.2
box(.3, .12, .3, mat['post'], GX, GY + .04, .97)                                     # supporto
cyl(.2, .06, mat['dark'], GX, GY + .02, GZ, rot=(math.pi / 2, 0, 0), v=40)           # cassa nera
cyl(.18, .02, mat['white'], GX, GY - .02, GZ, rot=(math.pi / 2, 0, 0), v=40)         # quadrante bianco
def lancetta(alzata, col):               # lancetta rossa: a zero punta in basso a sinistra; alzata punta in alto a destra
    a = math.radians(40 if alzata else 225)
    limb((GX, GY - .04, GZ), (GX + .15 * math.cos(a), GY - .04, GZ + .15 * math.sin(a)), .008, mat['rosso'], col=col, cap=False)
    cyl(.018, .02, mat['rosso'], GX, GY - .045, GZ, col=col, rot=(math.pi / 2, 0, 0), v=16)
# lampada da banco sopra il contagiri
cyl(.07, .03, mat['post'], 1.1, -.3, .84); limb((1.1, -.3, .85), (1.0, -.35, 1.45), .012, mat['post'], cap=False)
cyl(.07, .1, mat['luce'], .85, -.4, 1.42, rot=(math.radians(50), math.radians(-40), 0), v=20)
# tazza e cassetta del responsabile
cyl(.04, .09, mat['white'], -.4, -.55, .87)

# ================= CELLA DEL BANCO PROVA, a nord del vetro =================
box(6.0, 6.0, .02, mat['cella'], 0, 3.0, -.01)
box(6.0, .1, 3.2, mat['wall'], 0, 6.0, 1.6)                                          # parete di fondo
box(.1, 6.0, 3.2, mat['wall'], -3.0, 3.0, 1.6); box(.1, 6.0, 3.2, mat['wall'], 3.0, 3.0, 1.6)
# la supercar sui rulli, muso verso ovest (verso il ventilatore)
CAR = (0, 2.6)
box(4.5, 1.95, .55, mat['arancio'], CAR[0], CAR[1], .55)                              # scocca bassa
box(1.9, 1.6, .38, mat['arancio'], CAR[0] + .2, CAR[1], 1.0)                          # abitacolo
box(1.7, 1.5, .3, mat['celeste'], CAR[0] + .15, CAR[1], 1.02)                         # vetri
box(.25, 1.9, .06, mat['dark'], CAR[0] + 2.2, CAR[1], 1.05)                           # alettone
for sx in (-1, 1): box(.05, .05, .25, mat['dark'], CAR[0] + 2.2, CAR[1] + sx * .7, .92)
for wx in (-1.45, 1.4):
    for wy in (-.95, .95):
        cyl(.36, .3, mat['dark'], CAR[0] + wx, CAR[1] + wy, .36, rot=(math.pi / 2, 0, 0))
        cyl(.18, .32, mat['post'], CAR[0] + wx - .15, CAR[1] + wy, .12, rot=(math.pi / 2, 0, 0), v=16)   # rulli
        cyl(.18, .32, mat['post'], CAR[0] + wx + .15, CAR[1] + wy, .12, rot=(math.pi / 2, 0, 0), v=16)
cyl(.75, .4, mat['post'], -2.7, CAR[1], .85, rot=(0, math.pi / 2, 0), v=32)           # ventilatore davanti al muso
for x in (-1.5, 0, 1.5): box(.9, .25, .06, mat['luce'], x, 2.6, 3.1)                  # plafoniere della cella

ETICHETTE = [('VETRO', (-1.9, .25)), ('SUPERCAR', (0, 3.9)), ('CONTAGIRI', (1.15, -.15)), ('PORTA', (-2.05, -1.75)),
             ('BANCO', (-.2, -.9)), ('VENTILATORE', (-2.4, 3.6)), ('TECNICA', (-1.55, -2.45)), ('RESPONSABILE', (-1.25, -.95))]

def foglio_mani(q, F, col, tilt=.6):     # la fattura tenuta con due mani davanti al petto, inclinata verso chi legge
    p = (q['hL'] + q['hR']) / 2 + Vector((0, 0, .1)); a = math.atan2(F[1], F[0])
    o = box(.21, .004, .297, mat['white'], *p, rz=a - math.pi / 2, rx=tilt, col=col); return o
def martelletto(h, verso, col):          # martelletto da strumenti: manico marrone, testa grigio scuro
    h, v = Vector(h), Vector(verso).normalized()
    limb(h - v * .06, h + v * .16, .009, mat['marrone'], col=col, cap=False)
    limb(h + v * .16 + Vector((0, 0, -.035)), h + v * .16 + Vector((0, 0, .035)), .016, mat['post'], col=col, cap=False)
def cassetta(p, col):                    # cassetta degli attrezzi (beige) con maniglia
    box(.45, .2, .2, mat['beige'], p[0], p[1], p[2], col=col); box(.3, .03, .03, mat['dark'], p[0], p[1], p[2] + .13, col=col)

def state(i, col):
    if i == 0:
        # V1: lui al banco, accanto al contagiri spento, guarda l'orologio al polso sinistro; lei appena entrata, con la cassetta
        RO, RF = (-.6, -.95, 0), (-.8, -.6)
        P = dict(STAND); P.update(GeL=G(RO, RF, .12, -.22, 1.12), GhL=G(RO, RF, .3, -.02, 1.22))
        q = responsabile(RO, RF, P, col, gaze=Vector(G(RO, RF, .3, -.02, 1.22)) - Vector(G(RO, RF, .04, 0, 1.62)))
        box(.04, .05, .03, mat['white'], *G(RO, RF, .3, -.04, 1.25), col=col)               # orologio al polso
        TO, TF = (-1.9, -2.05, 0), (1, .75)
        P = dict(STAND); P.update(GeR=G(TO, TF, 0, .26, 1.15), GhR=G(TO, TF, .02, .27, .86))
        tecnica(TO, TF, P, col, gaze=Vector((-.6, -.95, 1.6)) - Vector(G(TO, TF, .02, 0, 1.52)))
        cassetta(G(TO, TF, .02, .27, .7), col)
        lancetta(False, col)
    elif i == 1:
        # V2: lei davanti al contagiri, la destra col martelletto sul bordo della cassa, la sinistra sul banco; lui dietro guarda
        TO, TF = (.9, -.85, 0), (-.4, 1)
        P = dict(STAND); P.update(GeR=(1.12, -.62, 1.12), GhR=(.82, -.45, 1.25), GeL=(.72, -.9, 1.05), GhL=(.62, -.62, .84))
        tecnica(TO, TF, P, col, gaze=Vector((GX, GY, GZ)) - Vector((.88, -.83, 1.52)))
        martelletto((.84, -.46, 1.24), (-.25, .2, 0), col)
        RO, RF = (-.35, -1.35, 0), (.8, .75)
        P = dict(STAND); P.update(GeL=G(RO, RF, .15, -.2, 1.08), GhL=G(RO, RF, .28, .08, 1.18),
                                  GeR=G(RO, RF, .15, .2, 1.08), GhR=G(RO, RF, .28, -.08, 1.15))   # braccia incrociate
        responsabile(RO, RF, P, col, gaze=Vector((GX, GY, GZ)) - Vector(G(RO, RF, .04, 0, 1.62)))
        cassetta((1.6, -.5, .93), col)
        lancetta(True, col)                                                                  # tic: la lancetta sale
    elif i == 2:
        # V3: lui legge la fattura con due mani; lei, in primo piano a destra, rimette il martelletto nella cassetta
        RO, RF = (-.6, -1.3, 0), (.3, -1)
        P = dict(STAND); P.update(GeL=G(RO, RF, .12, -.2, 1.1), GhL=G(RO, RF, .32, -.1, 1.2),
                                  GeR=G(RO, RF, .12, .2, 1.1), GhR=G(RO, RF, .32, .1, 1.2))
        q = responsabile(RO, RF, P, col, gaze=Vector(G(RO, RF, .34, 0, 1.3)) - Vector(G(RO, RF, .04, 0, 1.62)))
        foglio_mani(q, RF, col)
        TO, TF = (.05, -2.05, 0), (-.85, .8)
        P = dict(STAND); P.update(GeR=G(TO, TF, .15, .22, 1.0), GhR=G(TO, TF, .35, .3, .95))
        tecnica(TO, TF, P, col, gaze=Vector(G(RO, RF, .04, 0, 1.6)) - Vector(G(TO, TF, .02, 0, 1.52)))
        cassetta((1.6, -.5, .93), col)
        lancetta(True, col)
    else:
        # V4: lei gli restituisce il foglio, braccio teso, il foglio dritto verso di lui; lui lo guarda. Due righe scritte a mano.
        TO, TF = (.4, -1.3, 0), (-1, .05)
        P = dict(STAND); P.update(GeR=G(TO, TF, .25, .2, 1.28), GhR=(-.02, -1.27, 1.38))
        tecnica(TO, TF, P, col, gaze=Vector((-.75, -1.3, 1.6)) - Vector((.38, -1.3, 1.52)))
        box(.004, .21, .297, mat['white'], -.08, -1.25, 1.42, col=col)                          # il foglio, verso ovest (verso lui)
        for k, z in enumerate((1.47, 1.41)):
            box(.004, .15 - k * .02, .012, mat['dark'], -.084, -1.25, z, col=col)               # le due righe a mano
        RO, RF = (-.8, -1.35, 0), (1, 0)
        P = dict(STAND)
        responsabile(RO, RF, P, col, gaze=Vector((-.08, -1.25, 1.42)) - Vector((-.78, -1.35, 1.62)))
        cassetta((1.6, -.5, .93), col)
        lancetta(True, col)

# --- camere: posizione, punto guardato, angolo verticale in gradi
CAMS = [((-2.2, -2.9, 1.6), (.6, -.1, 1.15), 42),     # 1 dall'angolo sud-ovest: lei di spalle in primo piano a sinistra, lui al banco accanto al contagiri, dietro il vetro la supercar
        ((-.05, -1.05, 1.32), (.72, -.35, 1.26), 36),         # 2 da sud-ovest, all'altezza del contagiri: il quadrante grande a sinistra, il martelletto sul bordo, lei a destra di tre quarti; in fondo la supercar
        ((-.3, -2.75, 1.2), (-.55, -1.2, 1.45), 36),         # 3 dal basso, davanti a lui: legge la fattura; a destra la spalla di lei; dietro di lui il vetro e la supercar
        ((-.72, -1.78, 1.5), (.15, -1.12, 1.42), 38)]     # 4 sopra la spalla destra di lui: il foglio grande in primo piano, dietro il viso di lei; in alto a sinistra il contagiri con la lancetta su
# parete sud: si costruisce solo per i render delle vignette (nella sezione della pianta coprirebbe tutto)
def parete_sud():
    box(5.0, .1, 2.8, mat['wall'], 0, -3.2, 1.4)
    box(1.2, .05, .8, mat['beige'], 1.2, -3.15, 1.5)                                       # bacheca con i fogli di prova
camd = bpy.data.cameras.new('cam'); camd.sensor_fit = 'VERTICAL'; camd.clip_start = .03
parete_sud()
cam = bpy.data.objects.new('cam', camd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 477; sc.render.image_settings.file_format = 'PNG'
for i, (p, t, f) in enumerate(CAMS):
    col = []; state(i, col)
    cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y')
    camd.angle = math.radians(f); sc.render.filepath = f'{OUT}/v{i + 1}.png'; bpy.ops.render.render(write_still=True)
    for o in col: bpy.data.objects.remove(o, do_unlink=True)

# --- pagina 9:16 (1080×1920): 4 vignette una sotto l'altra, linea bianca di 4 px
from PIL import Image
page = Image.new('RGB', (1080, 1920), 'white')
for i in range(4): page.paste(Image.open(f'{OUT}/v{i + 1}.png').convert('RGB'), (0, i * 481))
page.save(f'{OUT}/scheletro.png'); page.save(f'{OUT}/scheletro_il_conto.webp', 'WEBP', quality=90)
print('fatto')
