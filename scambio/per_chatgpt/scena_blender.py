# Scena 3D: ufficio del personale sopra un'officina, ore 17:40. Nadia responsabile del personale, Ettore candidato, Nico il candidato dopo.
# Base: claude/scheletro_blender_cast.py (cast fisso). Coordinate: x verso la telecamera 1 (est), y da Ettore verso Nadia (nord), z su.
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

# --- CAST (uguale a claude/scheletro_blender_cast.py)
CAST = dict(
    ettore=dict(h=1.86, sh=1.10, hp=1.00, th=1.00, col=(.15, .35, .90), hair=(.35, .35, .35)),   # blu
    ada=dict(h=1.55, sh=0.88, hp=0.95, th=0.85, col=(.85, .15, .15), hair=(.80, .80, .80)),      # rosso
    bruno=dict(h=1.76, sh=1.15, hp=1.00, th=1.12, col=(.10, .55, .25), hair=(.10, .10, .10)),    # verde
    nadia=dict(h=1.64, sh=0.92, hp=0.95, th=0.85, col=(.55, .30, .85), hair=(.03, .03, .03)),    # viola
    tito=dict(h=1.34, sh=0.95, hp=0.95, th=0.85, col=(1.0, .50, 0.0), hair=(.30, .30, .30)),     # arancione
    gaia=dict(h=1.18, sh=0.95, hp=0.95, th=0.90, col=(1.0, .15, .80), hair=(.12, .12, .12)),     # magenta
    lia=dict(h=1.68, sh=0.92, hp=1.05, th=0.90, col=(0.0, .75, .85), hair=(.95, .90, .70)),      # azzurro
    nico=dict(h=1.83, sh=1.00, hp=0.90, th=0.80, col=(.95, .80, .10), hair=(.20, .20, .20)),     # giallo
)
COL = dict(floor=(.5, .5, .5), wall=(.86, .86, .84), dark=(.18, .18, .18), white=(1, 1, 1), skin=(.98, .72, .55),
    marrone=(.60, .40, .22), beige=(.85, .75, .55), rosa=(1, .75, .80), verdino=(.70, .90, .60), celeste=(.75, .88, 1),
    luce=(1, 1, .6), post=(.35, .35, .35))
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
    o, F = Vector(o), Vector(F).normalized(); S = F.cross(Vector((0, 0, 1))); up = Vector((0, 0, 1))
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
    hr = rh * (1.14 if nome == 'nico' else 1.045)
    sphere(hr, hair, H + up * .03 * k - g * .03, col)
    limb(H + g * rh * .82, H + g * rh * 1.18, .02, mat['skin'], col)
    for a, b, r in (('sL', 'eL', .05), ('eL', 'hL', .042), ('sR', 'eR', .05), ('eR', 'hR', .042), ('sL', 'sR', .06),
                    ('hipL', 'kL', .07), ('kL', 'fL', .06), ('hipR', 'kR', .07), ('kR', 'fR', .06)):
        limb(q[a], q[b], r * th, body, col)
    for s in 'LR': sphere(.045 * k, mat['skin'], q['h' + s], col)
    for f in ('fL', 'fR'): box(.24 * k, .1 * k, .07 * k, mat['dark'], *(q[f] + F * .07 * k + up * (-.015 * k)), rz=math.atan2(F.y, F.x), col=col)
    return q
def ettore(o, F, P=None, col=None, gaze=None): return fig('ettore', o, F, P, col, gaze)   # blu, 1,86 m
def nico(o, F, P=None, col=None, gaze=None): return fig('nico', o, F, P, col, gaze)       # giallo, 1,83 m
def nadia(o, F, P=None, col=None, gaze=None): return fig('nadia', o, F, P, col, gaze)     # viola, 1,64 m

# ================= STANZA: ufficio del personale, 4,4 m × 4,0 m, sopra l'officina =================
# Ancore: lampada da tavolo sulla scrivania (cerchio di luce); porta a vetri smerigliati (parete ovest, alle spalle di Ettore);
# vetrata sul capannone buio (parete sud, dietro Ettore); orologio rotondo sopra lo scaffale (parete nord, dietro Nadia).
box(4.4, 4.0, .02, mat['floor'], 0, 0, -.01)                                       # linoleum
box(1.1, 1.2, .02, mat['post'], -3.0, -1.0, -.01)                                  # pavimento del corridoio, fuori dalla porta
# parete ovest con il vano della porta (y da -1,45 a -0,55)
box(.1, .55, 2.7, mat['wall'], -2.2, -1.725, 1.35)
box(.1, 2.55, 2.7, mat['wall'], -2.2, .725, 1.35)
box(.1, .9, .6, mat['wall'], -2.2, -1.0, 2.4)                                      # sopra la porta
box(.1, 1.2, 2.7, mat['wall'], -3.5, -1.0, 1.35)                                   # muro del corridoio
cyl(.04, .9, mat['luce'], -3.4, -1.0, 2.45, rot=(math.pi / 2, 0, 0), v=16)         # neon del corridoio
box(4.4, .1, 2.7, mat['wall'], 0, 2.0, 1.35)                                       # parete nord
box(.1, 4.0, 2.7, mat['wall'], 2.2, 0, 1.35)                                       # parete est
# finestra sulla parete nord, a ovest dello scaffale: vetro celeste, lampione fuori
box(1.3, .04, 1.2, mat['celeste'], -1.2, 1.96, 1.55)
box(1.4, .2, .04, mat['white'], -1.2, 1.88, .93)
cyl(.06, .3, mat['luce'], -1.0, 2.6, 2.1, v=20)
# scaffale con i raccoglitori sulla parete nord, a est; sopra, l'orologio rotondo
box(1.4, .35, 1.9, mat['beige'], .9, 1.8, .95)
for r, z in enumerate((.45, .95, 1.45)):
    for j in range(7): box(.08, .28, .32, mat['marrone'], .35 + j * .17 + (r % 2) * .03, 1.75, z + .17)
cyl(.17, .04, mat['white'], .9, 1.95, 2.25, rot=(math.pi / 2, 0, 0), v=32)        # orologio
cyl(.18, .03, mat['post'], .9, 1.965, 2.25, rot=(math.pi / 2, 0, 0), v=32)
# scrivania di laminato (marrone) con le gambe grigie
box(1.6, .8, .04, mat['marrone'], 0, 0, .74)
for x in (-.75, .75):
    for y in (-.35, .35): box(.04, .04, .72, mat['post'], x, y, .36)
box(1.5, .03, .5, mat['post'], 0, .38, .45)                                        # pannello davanti alle gambe di Nadia
# lampada da tavolo a ovest sulla scrivania: base e braccio grigio scuro, testa giallo chiaro, abbassata
cyl(.08, .03, mat['post'], -.6, .1, .775)
limb((-.6, .1, .78), (-.52, .02, 1.12), .015, mat['post'], cap=False)
limb((-.52, .02, 1.12), (-.36, -.08, 1.04), .015, mat['post'], cap=False)
cyl(.08, .1, mat['luce'], -.33, -.1, 1.0, rot=(math.radians(-40), math.radians(25), 0), v=24)
cyl(.045, .1, mat['white'], .45, .2, .81)                                          # la tazza con il caffè freddo
# sedie: due sedie da ufficio grigio scuro
def sedia(x, y, verso):
    box(.48, .46, .06, mat['post'], x, y, .46)
    box(.46, .05, .5, mat['post'], x, y - verso * .23, .75)
    cyl(.025, .42, mat['post'], x, y, .22)
sedia(0, -.7, 1); sedia(0, .82, -1)
box(.5, .1, .5, mat['beige'], 0, -.97, .75)                                       # il cappotto cammello piegato sullo schienale di Ettore

ETICHETTE = [('PORTA', (-1.85, -1.0)), ('VETRATA', (0, -1.75)), ('FINESTRA', (-1.2, 1.7)), ('SCAFFALE', (.9, 1.45)),
             ('LAMPADA', (-1.0, .3)), ('ETTORE', (-.6, -.95)), ('NADIA', (-.6, 1.05)), ('NICO', (-2.95, -.55))]

EO, EF = (0, -.74, 0), (0, 1, 0)        # Ettore seduto, guarda verso nord
NO, NF = (0, .87, 0), (0, -1, 0)        # Nadia seduta, guarda verso sud
SIT = dict(pelvis=(-.04, 0, .56), neck=(-.03, 0, 1.08), head=(-.01, 0, 1.25), sL=(-.03, -.2, 1.03), sR=(-.03, .2, 1.03),
           hipL=(0, -.1, .52), hipR=(0, .1, .52), kL=(.42, -.11, .55), kR=(.42, .11, .55), fL=(.46, -.11, .05), fR=(.46, .11, .05))

def foglio(x, y, col, z=.765, rz=0.):  return box(.21, .297, .004, mat['white'], x, y, z, rz=rz, col=col)
def penna(x, y, col, rz=.3): return cyl(.007, .14, mat['rosa'], x, y, .77, col=col, rot=(math.pi / 2, 0, rz), v=10)
def occhiali(p, col, aperti=True):       # occhiali da lettura: due anelli celeste
    for dx in (-.03, .03): cyl(.02 if aperti else .014, .008, mat['celeste'], p.x + dx, p.y, p.z, col=col, rot=(math.pi / 2, 0, 0), v=16)
def ombra_dietro_porta(col):              # l'ombra di Nico sul vetro smerigliato (grigio scuro)
    box(.03, .28, .9, mat['dark'], -2.14, -1.0, 1.45, col=col); cyl(.1, .03, mat['dark'], -2.14, -1.0, 1.98, col=col, rot=(0, math.pi / 2, 0))
def porta(col, aperta=False):            # porta a vetri smerigliati: telaio beige, vetro celeste; cerniera a sud
    if not aperta:
        box(.05, .9, 2.1, mat['beige'], -2.2, -1.0, 1.05, col=col); box(.06, .6, 1.2, mat['celeste'], -2.2, -1.0, 1.35, col=col)
        cyl(.02, .1, mat['post'], -2.14, -.65, 1.0, col=col, rot=(0, math.pi / 2, 0))
    else:                                # aperta verso l'interno, contro la parete sud del vano
        box(.9, .05, 2.1, mat['beige'], -1.75, -1.45, 1.05, col=col); box(.6, .06, 1.2, mat['celeste'], -1.75, -1.45, 1.35, col=col)
        cyl(.02, .1, mat['post'], -1.37, -1.40, 1.0, col=col, rot=(math.pi / 2, 0, 0))

def state(i, col):
    teste = Vector((0, -.74, 1.27)); testn = Vector((0, .87, 1.12))
    # --- Ettore: seduto, mani larghe e ferme sul piano, ai due lati del posto vuoto davanti a lui
    P = dict(SIT); P.update(GeL=(-.26, -.62, .9), GhL=(-.2, -.3, .785), GeR=(.26, -.62, .9), GhR=(.2, -.3, .785))
    if i == 0: g = testn - teste                                   # guarda Nadia
    elif i == 1: g = Vector((-.2, -.3, .78)) - teste               # guarda l'orologio al polso sinistro, la mano resta sul piano
    elif i == 2: g = testn - teste                                 # guarda Nadia, la lampada lo prende da sotto
    else: g = Vector((0, -.2, .77)) - teste                        # guarda la penna davanti a sé
    ettore(EO, EF, P, col, gaze=g)
    box(.04, .05, .03, mat['white'], -.2, -.36, .8, col=col)      # orologio d'epoca al polso sinistro (quadrante bianco)
    if i < 3:
        # --- Nadia seduta: legge il curriculum (una pagina) con gli occhiali; in 3 lo spinge con la penna verso Ettore
        Q = dict(SIT)
        if i < 2:
            Q.update(GeL=(-.22, .62, .88), GhL=(-.1, .32, 1.0), GeR=(.22, .62, .88), GhR=(.1, .32, 1.0))
            nadia(NO, NF, Q, col, gaze=Vector((0, .3, .98)) - testn)
            foglio(0, .3, col, z=1.0); bpy.data.objects[-1].rotation_euler = (math.radians(60), 0, 0)
            occhiali(Vector((0, .74, 1.13)), col)
            penna(.15, .2, col)
            ombra_dietro_porta(col)
        else:
            Q.update(GeL=(.3, .55, .82), GhL=(.25, .25, .775), GeR=(-.15, .4, .86), GhR=(-.03, -.1, .78))
            nadia((0, .8, 0), NF, Q, col, gaze=teste - testn)
            foglio(0, -.16, col); penna(.06, -.16, col, rz=.1)
            occhiali(Vector((0, .74, .98)), col)                   # occhiali lasciati cadere sulla catenella, sul petto
            ombra_dietro_porta(col)
        porta(col)
    else:
        # --- Nadia in piedi alla porta aperta: sinistra sulla maniglia, destra fa segno a Nico di entrare
        Q = dict(STAND); Q.update(GeL=(-1.6, -1.25, 1.05), GhL=(-1.4, -1.38, 1.0), GeR=(-1.75, -.75, 1.15), GhR=(-1.95, -.85, 1.2))
        nadia((-1.65, -.95, 0), (-1, -.15, 0), Q, col, gaze=Vector((-2.8, -1.0, 1.65)) - Vector((-1.65, -.95, 1.5)))
        occhiali(Vector((-1.75, -.95, 1.2)), col)
        porta(col, aperta=True)
        foglio(0, -.2, col); penna(.06, -.2, col, rz=.1)
    # --- Nico: in piedi nel corridoio, davanti alla porta; in 4 si vede, prima è dietro il vetro
    R = dict(STAND); R.update(GeL=(-2.85, -1.2, 1.15), GhL=(-2.75, -1.1, 1.0), GeR=(-2.85, -.8, 1.15), GhR=(-2.75, -.85, .9))
    nico((-2.95, -1.0, 0), (1, 0, 0), R, col, gaze=Vector((1, .05, -.05)))
    if i == 3: cyl(.09, .06, mat['dark'], -2.72, -1.1, 1.0, col=col)   # berretto in mano

# --- camere: posizione, punto guardato, angolo verticale in gradi
CAMS = [((2.0, .05, 1.25), (-1.0, -.1, 1.1), 34),      # 1 di lato, dalla parete est: Ettore a sinistra, Nadia a destra, la porta in fondo a sinistra
        ((.8, -1.85, 1.3), (-.2, .85, 1.12), 27),      # 2 dietro la spalla destra di Ettore: Nadia legge, dietro di lei finestra, scaffale e orologio
        ((.5, .62, 1.15), (-.12, -.7, .98), 36),       # 3 sopra la spalla sinistra di Nadia: il suo braccio spinge foglio e penna fino alle mani di Ettore, illuminato da sotto; dietro la vetrata
        ((1.95, 1.75, 2.5), (-.9, -.75, .75), 50)]      # 4 dall'alto, angolo nord-est: Ettore solo nel cerchio della lampada, Nadia alla porta aperta, Nico nel corridoio
# parete sud: vetrata sul capannone (vetro celeste, telaio grigio scuro), sotto un parapetto grigio.
# Si costruisce solo per i render delle vignette: nella pianta delle camere coprirebbe la sezione di lato.
def parete_sud():
    box(4.4, .1, .9, mat['post'], 0, -2.0, .45)
    box(4.2, .03, 1.5, mat['celeste'], 0, -2.0, 1.65)
    for x in (-1.4, 0, 1.4): box(.05, .06, 1.5, mat['post'], x, -2.0, 1.65)
    box(1.2, .8, 1.2, mat['post'], -.6, -3.2, 1.0)                                     # una macchina spenta nel capannone, oltre il vetro
    box(.12, .04, .08, mat['verdino'], .9, -3.6, 2.2)                                  # la piccola luce di emergenza in fondo al capannone
    box(4.4, 2.0, .02, mat['post'], 0, -3.6, .38)                                      # pavimento del capannone, più in basso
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
page.save(f'{OUT}/scheletro_scelga_lei.webp', 'WEBP', quality=90)
print('fatto')
