# Gera scenes/Fase2_LuisCorreia.tscn
# Fase 2 — Luís Correia (PI): "Praias, dunas e o encontro do rio com o mar"
# Roteiro: /workspace/tdn/luis_correia/roteiro_fase2.md (~17.500 px, 8 seções, 13 placas, falas lc_01..11).
# Uso: python3 tools/gerar_luis_correia.py
import os
from PIL import Image
import numpy as np

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CHAO_Y = 780
FIM_X = 17500

LC = 'res://sprites/luis_correia/'
SC2 = 'res://sprites/scenery_v2/'

ext = []
def res(tipo, path):
    for t, p, i in ext:
        if p == path:
            return i
    i = '%d_r' % (len(ext) + 1)
    ext.append((tipo, path, i))
    return i

def S(path): return res('PackedScene', path)
def T(path): return res('Texture2D', path)
def SC(path): return res('Script', path)

subs = []
def sub_rect(w, h):
    i = 'Rect_%d' % (len(subs) + 1)
    subs.append('[sub_resource type="RectangleShape2D" id="%s"]\nsize = Vector2(%g, %g)\n' % (i, w, h))
    return i

nodes = []
cont = {}
def nome(pref):
    cont[pref] = cont.get(pref, 0) + 1
    return '%s%d' % (pref, cont[pref])
def v(x, y): return 'Vector2(%g, %g)' % (x, y)
def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
def ext_(i): return 'ExtResource("%s")' % i

def node(name, parent, typ=None, inst=None, props=None, groups=None):
    h = '[node name="%s"' % name
    if typ: h += ' type="%s"' % typ
    if parent is not None: h += ' parent="%s"' % parent
    if inst: h += ' instance=ExtResource("%s")' % inst
    if groups: h += ' groups=[%s]' % ', '.join(q(g) for g in groups)
    h += ']'
    lines = [h]
    for k, val in (props or {}).items():
        lines.append('%s = %s' % (k, val))
    nodes.append('\n'.join(lines) + '\n')
    return name

def tam(tex):
    return Image.open(P + tex[6:]).size

# ---------------- Raiz ----------------
node('Fase2_LuisCorreia', None, 'Node2D', props={'script': ext_(SC('res://scripts/Fase2_LuisCorreia.gd'))})

# ---------------- Fundos ----------------
node('ParallaxCeu', '.', 'Parallax2D', props={'z_index': -30, 'scroll_scale': v(0.1, 0), 'repeat_size': v(2560, 0), 'repeat_times': 4})
node('Sprite2D', 'ParallaxCeu', 'Sprite2D', props={'texture': ext_(T(SC2 + 'ceu.png')), 'centered': 'false', 'position': v(0, -240)})

def _fundo_suave(nome_arq, fade_esq, fade_dir):
    """Bordas em degradê alfa (e borda direita = espelho da esquerda) para as cópias repetidas emendarem sem corte."""
    src = Image.open(P + LC[6:] + nome_arq).convert('RGBA')
    a = np.asarray(src).astype(np.float32).copy()
    h, w = a.shape[:2]
    if fade_dir > 0:
        m = a[:, :fade_dir][:, ::-1]
        tt = np.linspace(0.0, 1.0, fade_dir, dtype=np.float32)[None, :, None]
        tt = tt * tt * (3 - 2 * tt)
        a[:, w - fade_dir:] = a[:, w - fade_dir:] * (1 - tt) + m * tt
    alfa = np.ones(w, dtype=np.float32)
    if fade_esq > 0:
        tt = np.linspace(0.0, 1.0, fade_esq, dtype=np.float32)
        alfa[:fade_esq] = tt * tt * (3 - 2 * tt)
    a[..., 3] = a[..., 3] * alfa[None, :]
    saida = nome_arq.replace('.png', '_suave.png')
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(P + LC[6:] + saida)
    return LC + saida

FADE_FUNDO = 380
FUNDO_PRAIA = _fundo_suave('lc_fundo_praia.png', FADE_FUNDO, FADE_FUNDO)
FUNDO_LAGOA = _fundo_suave('lc_fundo_dunas_lagoa.png', FADE_FUNDO, FADE_FUNDO)
FUNDO_PORTO = _fundo_suave('lc_porto_encontro.png', FADE_FUNDO, FADE_FUNDO)
ESC_FUNDO = 0.86
REPEAT_FUNDO = round(2400 * ESC_FUNDO - FADE_FUNDO * ESC_FUNDO, 1)
# textura 2400x1351 * 0.86 -> 2064x1162; topo em -110 cobre de -110 a 1052
for nm_p, tex_p, z_p, alfa0 in [('ParallaxPraia', FUNDO_PRAIA, -20, 1), ('ParallaxLagoa', FUNDO_LAGOA, -19, 0), ('ParallaxPorto', FUNDO_PORTO, -18, 0)]:
    node(nm_p, '.', 'Parallax2D', props={'z_index': z_p, 'scroll_scale': v(0.28, 0.06), 'repeat_size': v(REPEAT_FUNDO, 0), 'repeat_times': 5,
                                        'modulate': 'Color(1, 1, 1, %d)' % alfa0})
    node('Sprite2D', nm_p, 'Sprite2D', props={'texture': ext_(T(tex_p)), 'centered': 'false', 'position': v(0, -110), 'scale': v(ESC_FUNDO, ESC_FUNDO)})

node('Nuvens', '.', 'Node2D', props={'z_index': -15})
NUV = S('res://scenes/Nuvem.tscn')
for x, y in [(1500, 80), (4200, 60), (7000, 90), (9900, 70), (12800, 85), (15600, 60)]:
    node(nome('Nuvem'), 'Nuvens', inst=NUV, props={'position': v(x, y)})

# ---------------- Decoração ----------------
node('Decoracao', '.', 'Node2D')

def prop(tex, x, y=CHAO_Y, alt=None, larg=None, z=-4, sink=8, flip=False, nm=None, parent='Decoracao', mod=None):
    w, h = tam(tex)
    if alt:
        e = alt / float(h)
    elif larg:
        e = larg / float(w)
    else:
        e = 1.0
    sw, sh = w * e, h * e
    props = {
        'texture': ext_(T(tex)),
        'centered': 'false',
        'z_index': z,
        'position': v(round(x - sw / 2.0, 1), round(y - sh + sink, 1)),
        'scale': v(round(e, 4), round(e, 4)),
    }
    if flip:
        props['flip_h'] = 'true'
    if mod:
        props['modulate'] = mod
    return node(nm or nome('Prop'), parent, 'Sprite2D', props=props)

def voando(tex, x, y, larg, z=-8, flip=False, nm=None, mod=None):
    """Peça solta no céu/no mar (pipas, kitesurfista), centralizada em (x, y)."""
    w, h = tam(tex)
    e = larg / float(w)
    props = {'texture': ext_(T(tex)), 'centered': 'true', 'z_index': z, 'position': v(x, y), 'scale': v(round(e, 4), round(e, 4))}
    if flip:
        props['flip_h'] = 'true'
    if mod:
        props['modulate'] = mod
    return node(nm or nome('Voa'), 'Decoracao', 'Sprite2D', props=props)

BAND = SC('res://scripts/Bandeirolas.gd')
CORES_FESTA = 'PackedColorArray(0.95, 0.28, 0.22, 1, 0.98, 0.82, 0.20, 1, 0.18, 0.58, 0.88, 1, 0.22, 0.68, 0.36, 1)'
def bandeirolas(x, y, larg, nm=None):
    node(nm or nome('Bandeirolas'), 'Decoracao', 'Node2D', props={
        'position': v(x, y), 'script': ext_(BAND), 'largura': str(larg), 'barriga': '44', 'cores': CORES_FESTA, 'z_index': -3})

# --- 1. Chegada pelo coqueiral (0–2600) ---
prop(LC + 'lc_coqueiro.png', 120, CHAO_Y, alt=470, z=-6, sink=10)
prop(LC + 'lc_coqueiros3.png', 1250, CHAO_Y, alt=430, z=-7, sink=10)
prop(LC + 'lc_restinga.png', 760, CHAO_Y, larg=300, z=-5, sink=6)
prop(LC + 'lc_casa_praia.png', 2150, CHAO_Y, alt=300, z=-6, sink=8)
prop(LC + 'lc_coqueiro.png', 2500, CHAO_Y, alt=440, z=-7, sink=10, flip=True)

# --- 2. Cidade, Igreja Matriz e CRAS (2600–5400) ---
prop(LC + 'lc_igreja_matriz.png', 3450, CHAO_Y, alt=600, z=-5, sink=12, nm='IgrejaMatriz')
bandeirolas(2820, CHAO_Y - 380, 460)
bandeirolas(4060, CHAO_Y - 380, 420)
prop(LC + 'lc_quiosque.png', 4520, CHAO_Y, alt=250, z=-6, sink=8)

CRAS_X = 5060
CRAS_ESC_FUNDO = 0.88
CRAS_RECUO = 44.0
CRAS_BASE_Y = CHAO_Y - CRAS_RECUO
CRAS_ALT = 445.0 * CRAS_ESC_FUNDO
cw, ch = tam(LC + 'lc_cras.png')
ce = CRAS_ALT / float(ch)
cras_w = cw * ce
cras_x0 = round(CRAS_X - cras_w / 2.0, 1)
cras_y0 = round(CRAS_BASE_Y - CRAS_ALT + 10 * CRAS_ESC_FUNDO, 1)
node('CRAS', 'Decoracao', 'Sprite2D', props={
    'texture': ext_(T(LC + 'lc_cras.png')), 'centered': 'false', 'z_index': -5,
    'position': v(cras_x0, cras_y0), 'scale': v(round(ce, 4), round(ce, 4)),
})
# plaquinha "CRAS / Casa da Comunidade" na fachada, acima da porta (entre a porta e o telhado)
node('PlacaCRAS', 'Decoracao/CRAS', 'Label', props={
    'offset_left': round(cw * 0.36), 'offset_top': round(ch * 0.335),
    'offset_right': round(cw * 0.64), 'offset_bottom': round(ch * 0.44),
    'text': q('CRAS\nCasa da Comunidade'),
    'horizontal_alignment': 1, 'vertical_alignment': 1, 'autowrap_mode': 2,
    'theme_override_colors/font_color': 'Color(0.14, 0.24, 0.42, 1)',
    'theme_override_colors/font_outline_color': 'Color(1, 0.98, 0.90, 1)',
    'theme_override_constants/outline_size': 4,
    'theme_override_font_sizes/font_size': 24,
})

# --- 3. Lagoa do Sobradinho e dunas douradas (5400–7600) ---
prop(LC + 'lc_duna_grande.png', 6250, CHAO_Y, larg=1500, z=-7, sink=4, nm='DunaLagoa')
prop(LC + 'lc_coqueiros3.png', 5560, CHAO_Y, alt=400, z=-6, sink=10)
prop(LC + 'lc_restinga.png', 7060, CHAO_Y, larg=330, z=-5, sink=6)
prop(LC + 'lc_duna_pequena.png', 7420, CHAO_Y, larg=620, z=-7, sink=4)

# --- 4. Dunas móveis e mirante do vento (7600–9600) ---
prop(LC + 'lc_duna_grande.png', 8500, CHAO_Y, larg=1400, z=-7, sink=4, flip=True, nm='DunaVento')
prop(LC + 'lc_restinga.png', 7900, CHAO_Y, larg=300, z=-5, sink=6)
prop(LC + 'lc_coqueiro.png', 9450, CHAO_Y, alt=450, z=-6, sink=10)
voando(LC + 'lc_pipa_vermelha.png', 8050, 230, 230)
voando(LC + 'lc_pipa_azul.png', 8560, 160, 250)
voando(LC + 'lc_pipa_vermelha.png', 9100, 260, 190, flip=True)

# --- 5. Praia do Coqueiro e kitesurf (9600–12000) ---
prop(LC + 'lc_coqueiros3.png', 9850, CHAO_Y, alt=440, z=-6, sink=10)
prop(LC + 'lc_prancha.png', 10620, CHAO_Y, alt=210, z=-5, sink=6, nm='PranchaKite')
prop(LC + 'lc_coqueiro.png', 11850, CHAO_Y, alt=460, z=-6, sink=10, flip=True)
voando(LC + 'lc_pipa_azul.png', 10300, 190, 240)
voando(LC + 'lc_pipa_vermelha.png', 11450, 170, 230)
voando(LC + 'lc_kitesurfista.png', 11200, 520, 250, z=-9, nm='KitesurfistaMar')

# --- 6. Árvore Penteada (PI-116, Arrombado) (12000–13800) ---
prop(LC + 'lc_arvore_penteada.png', 12950, CHAO_Y, alt=560, z=-5, sink=12, nm='ArvorePenteada')
prop(LC + 'lc_coqueiro.png', 12180, CHAO_Y, alt=430, z=-7, sink=10)
prop(LC + 'lc_restinga.png', 13620, CHAO_Y, larg=300, z=-5, sink=6)

# --- 7. Manguezal da APA, tartarugas e caranguejos (13800–15800) ---
prop(LC + 'lc_mangue.png', 14250, CHAO_Y, alt=520, z=-6, sink=10, nm='Mangue1')
prop(LC + 'lc_mangue_menor.png', 14800, CHAO_Y, alt=400, z=-6, sink=10, nm='Mangue2')
prop(LC + 'lc_garca.png', 14560, CHAO_Y, alt=230, z=-5, sink=6, nm='Garca')
prop(LC + 'lc_mangue.png', 15450, CHAO_Y, alt=470, z=-6, sink=10, flip=True, nm='Mangue3')
voando(LC + 'lc_peixe_boi.png', 15100, 600, 230, z=-9, nm='PeixeBoi', mod='Color(1, 1, 1, 0.85)')

# --- 8. Atalaia, Porto Amarração e o encontro do rio com o mar (15800–17500) ---
prop(LC + 'lc_calcadao.png', 16050, CHAO_Y, larg=560, z=-6, sink=6, nm='Calcadao')
prop(LC + 'lc_quiosque.png', 16420, CHAO_Y, alt=230, z=-6, sink=8)
prop(LC + 'lc_barco_pesca.png', 16650, CHAO_Y, larg=330, z=-5, sink=6, nm='BarcoPesca')
prop(LC + 'lc_molhe.png', 17150, CHAO_Y - 250, larg=900, z=-8, sink=0, nm='MolheFundo')
prop(LC + 'lc_coqueiro.png', 15880, CHAO_Y, alt=440, z=-7, sink=10)
bandeirolas(16900, CHAO_Y - 330, 420, 'BandeirolasChegada')

# ---------------- Pessoas animadas ----------------
node('Pessoas', '.', 'Node2D')
PA = SC('res://scripts/PessoaAnimada.gd')
def pessoa(nm_sp, x, y=CHAO_Y, alt=185, fps=3.0, fase=0.0, esq=False, anda=0.0):
    props = {'script': ext_(PA), 'position': v(x, y), 'pasta': q(LC[:-1]),
             'nome': q(nm_sp), 'altura': '%g' % alt, 'fps': '%g' % fps, 'z_index': -2}
    if fase: props['fase'] = '%g' % fase
    if esq: props['olha_esquerda'] = 'true'
    if anda: props['anda'] = '%g' % anda
    node(nome('Pessoa'), 'Pessoas', 'Sprite2D', props=props)

pessoa('lc_pescador', 2320, CHAO_Y, alt=175, fps=2.2)
pessoa('lc_crianca_bola', 4060, CHAO_Y, alt=160, fps=3.2, fase=0.3)
# CRAS – pessoas animadas na frente da casa, um pouco ao fundo (menores)
pessoa('lc_crianca_bola', 4830, CRAS_BASE_Y, alt=150 * CRAS_ESC_FUNDO, fps=3.0, fase=0.1)
pessoa('lc_pescador', 5290, CRAS_BASE_Y, alt=170 * CRAS_ESC_FUNDO, fps=2.2, fase=0.4, esq=True)
pessoa('lc_instrutora_kite', 10800, CHAO_Y, alt=200, fps=2.6, fase=0.2)
pessoa('lc_pescador', 16260, CHAO_Y, alt=175, fps=2.2, fase=0.5, esq=True)
pessoa('lc_crianca_bola', 1400, CHAO_Y, alt=160, fps=3.0, fase=0.6)

# ---------------- Terreno (areia clara contínua) ----------------
node('Terreno', '.', 'Node2D')
CHAO = S('res://scenes/ChaoAreia.tscn')
CHAO_TEX = T(LC + 'lc_chao_areia.png')

def chao_span(x0, x1, y=CHAO_Y, pref='Chao'):
    x = x0
    while x + 1080 <= x1:
        node(nome(pref), 'Terreno', inst=CHAO, props={'position': v(x, y)})
        x += 1080
    if x1 - x > 1:
        w = x1 - x
        nm = node(nome(pref), 'Terreno', 'StaticBody2D', props={'position': v(x, y), 'collision_layer': 1, 'collision_mask': 6})
        node('Sprite2D', 'Terreno/' + nm, 'Sprite2D', props={
            'position': v(0, -42), 'scale': v(0.5, 0.5), 'texture': ext_(CHAO_TEX), 'centered': 'false',
            'region_enabled': 'true', 'texture_repeat': 2, 'region_rect': 'Rect2(0, 0, %d, 970)' % (w * 2),
        })
        node('CollisionShape2D', 'Terreno/' + nm, 'CollisionShape2D', props={
            'position': v(w / 2.0, 200), 'shape': 'SubResource("%s")' % sub_rect(w, 400),
        })

chao_span(-600, FIM_X + 600, CHAO_Y, 'Areia')

def plat_sprite(tex, x, y, larg, pref, topo_frac=0.12, col_frac=0.8):
    """Plataforma de mão única com sprite próprio (duna, coral, passarela). y = altura onde se pisa."""
    w, h = tam(tex)
    e = larg / float(w)
    sw, sh = w * e, h * e
    nm = node(nome(pref), 'Terreno', 'StaticBody2D', props={'position': v(x, y), 'collision_layer': 1, 'collision_mask': 6})
    node('Sprite2D', 'Terreno/' + nm, 'Sprite2D', props={
        'texture': ext_(T(tex)), 'centered': 'false',
        'position': v(round(-sw / 2.0, 1), round(-sh * topo_frac, 1)), 'scale': v(round(e, 4), round(e, 4)),
    })
    node('CollisionShape2D', 'Terreno/' + nm, 'CollisionShape2D', props={
        'position': v(0, 12), 'shape': 'SubResource("%s")' % sub_rect(round(sw * col_frac), 24), 'one_way_collision': 'true',
    })

PLAT = S('res://scenes/PlataformaFlutuante.tscn')
def plat(x, y, pref='Plat'):
    node(nome(pref), 'Terreno', inst=PLAT, props={'position': v(x, y)})

# tutorial
plat_sprite(LC + 'lc_duna_pequena.png', 1040, 620, 420, 'DunaTut', 0.10, 0.7)
# 2. rota de cima pelos telhados da cidade (longe das placas)
for x, y in [(4440, 560), (4530, 430), (4620, 320)]:
    plat_sprite(LC + 'lc_duna_pequena.png', x, y, 300, 'DunaTelhado', 0.10, 0.75)
# 3. dunas da Lagoa do Sobradinho
plat_sprite(LC + 'lc_duna_pequena.png', 5900, 620, 460, 'Duna', 0.10, 0.7)
plat_sprite(LC + 'lc_duna_pequena.png', 6250, 470, 460, 'Duna', 0.10, 0.7)
plat_sprite(LC + 'lc_duna_pequena.png', 6620, 600, 460, 'Duna', 0.10, 0.7)
# 4. dunas móveis e mirante do vento
plat_sprite(LC + 'lc_duna_pequena.png', 8150, 610, 460, 'Duna', 0.10, 0.7)
plat_sprite(LC + 'lc_duna_pequena.png', 8500, 450, 480, 'Mirante', 0.10, 0.7)
plat_sprite(LC + 'lc_duna_pequena.png', 8880, 590, 460, 'Duna', 0.10, 0.7)
# 5. pedras/corais na maré baixa
plat_sprite(LC + 'lc_pedra_coral.png', 10950, 640, 300, 'Coral', 0.18, 0.8)
plat_sprite(LC + 'lc_corais.png', 11300, 560, 520, 'Corais', 0.22, 0.8)
plat_sprite(LC + 'lc_pedra_coral.png', 11650, 640, 300, 'Coral', 0.18, 0.8)
# 6. atrás da copa da Árvore Penteada (tesouro escondido)
plat_sprite(LC + 'lc_duna_pequena.png', 13300, 560, 380, 'DunaArvore', 0.10, 0.7)
# 7. passarela de madeira sobre o mangue
plat_sprite(LC + 'lc_passarela.png', 14650, 630, 520, 'Passarela', 0.30, 0.7)
plat_sprite(LC + 'lc_passarela.png', 15150, 560, 520, 'Passarela', 0.30, 0.7)
# 8. molhe do porto
plat_sprite(LC + 'lc_pedra_coral.png', 16800, 640, 300, 'PedraMolhe', 0.18, 0.8)

node('Limites', '.', 'StaticBody2D', props={'collision_layer': 1, 'collision_mask': 0})
r_lim = sub_rect(40, 4000)
node('ParedeEsq', 'Limites', 'CollisionShape2D', props={'position': v(-20, 400), 'shape': 'SubResource("%s")' % r_lim})
node('ParedeDir', 'Limites', 'CollisionShape2D', props={'position': v(FIM_X + 20, 400), 'shape': 'SubResource("%s")' % r_lim})

# ---------------- Tesouros ----------------
node('Tesouros', '.', 'Node2D')
GEMA = S('res://scenes/Gema.tscn')
total_tesouros = 0
def gema(x, y):
    global total_tesouros
    total_tesouros += 1
    node(nome('Gema'), 'Tesouros', inst=GEMA, props={'position': v(x, y)})
def tesouro_esp(x, y, tex, nm_txt, pref):
    global total_tesouros
    total_tesouros += 1
    node(nome(pref), 'Tesouros', inst=GEMA, props={'position': v(x, y), 'textura': ext_(T(tex)), 'nome': q(nm_txt)})

GEMAS = [
    (820, 700), (1040, 540), (1500, 700),
    (2900, 700), (3760, 480), (3860, 350), (3960, 240), (4150, 700),
    (5650, 700), (5900, 540), (6250, 390), (6620, 520), (7250, 700),
    (7850, 700), (8150, 530), (8500, 370), (8880, 510), (9300, 700),
    (9750, 700), (10950, 560), (11300, 480), (11650, 560),
    (12300, 700), (13300, 480), (13600, 700),
    (14000, 700), (14650, 550), (15150, 480), (15600, 700),
    (16000, 700), (16800, 560), (17050, 700),
]
for x, y in GEMAS:
    gema(x, y)
for x, y in [(1650, 700), (4300, 700), (6900, 700), (10100, 700), (12600, 700), (15300, 700)]:
    tesouro_esp(x, y, LC + 'lc_coco.png', 'Coco verde', 'Coco')
for x, y in [(600, 700), (3300, 700), (7400, 700), (11100, 700), (13850, 700), (16500, 700)]:
    tesouro_esp(x, y, LC + 'lc_concha.png', 'Concha', 'Concha')
for x, y in [(2700, 700), (6450, 520), (11050, 700), (14900, 700), (17250, 700)]:
    tesouro_esp(x, y, LC + 'lc_estrela.png', 'Estrela-do-mar', 'Estrela')
for x, y in [(8500, 300), (10400, 700), (11500, 700), (8050, 700)]:
    tesouro_esp(x, y, LC + 'lc_mini_pipa.png', 'Pipa de kitesurf', 'MiniPipa')
for x, y in [(11800, 700), (14400, 700), (15500, 700)]:
    tesouro_esp(x, y, LC + 'lc_tartaruguinha.png', 'Tartaruguinha', 'Tartaruguinha')
for x, y in [(14300, 700), (15000, 700), (15250, 700)]:
    tesouro_esp(x, y, LC + 'lc_caranguejo.png', 'Caranguejo', 'Caranguejo')

node('Caixotes', '.', 'Node2D')
CAIX = S('res://scenes/Caixote.tscn')
for x, y, c in [(1900, 490, 'gema'), (6800, 490, 'cajuina'), (9200, 490, 'gema'), (12450, 490, 'rapadura'), (15700, 490, 'gema')]:
    node(nome('Caixote'), 'Caixotes', inst=CAIX, props={'position': v(x, y), 'content_type': q(c)})

node('Faisca', '.', inst=S('res://scenes/Faisca.tscn'), props={'position': v(660, CHAO_Y)})

node('Checkpoints', '.', 'Node2D')
CK = S('res://scenes/Checkpoint.tscn')
for x in [5400, 9600, 13800]:
    node(nome('Checkpoint'), 'Checkpoints', inst=CK, props={'position': v(x, CHAO_Y)})

# ---------------- Bichinhos simpáticos ----------------
node('Inimigos', '.', 'Node2D')
for cena, x, extra in [
    ('InimigoTatu', 1480, {'patrol_distance': 110}),
    ('InimigoSeriema', 7150, {'patrol_distance': 100}),
    ('InimigoTatu', 9350, {'patrol_distance': 90}),
    ('InimigoSeriema', 11900, {'patrol_distance': 110}),
]:
    props = {'position': v(x, CHAO_Y)}
    for kk, val in extra.items():
        props[kk] = '%g' % val
    node(nome(cena[7:]), 'Inimigos', inst=S('res://scenes/%s.tscn' % cena), props=props)

# ---------------- 13 placas educativas ----------------
node('Placas', '.', 'Node2D', props={'z_index': -1})
PL = S('res://scenes/PlacaInfo.tscn')
PG = S('res://scenes/PlacaGrande.tscn')
def placa(x, txt, y=CHAO_Y, nm=None):
    node(nm or nome('Placa'), 'Placas', inst=PL, props={'position': v(x, y), 'texto': q(txt)})
def placa_grande(x, titulo, txt, y=CHAO_Y, nm=None, larg=560, alt=240):
    node(nm or nome('PlacaGrande'), 'Placas', inst=PG, props={
        'position': v(x, y), 'titulo': q(titulo), 'texto': q(txt), 'largura': larg, 'altura': alt + 55})

placa(400, 'Bem-vindo a Luís Correia!', CHAO_Y, 'PlacaBemVindo')
placa_grande(1400, 'Maior litoral', 'Luís Correia tem o maior litoral do Piauí: cerca de 46 km de praias, mais da metade do litoral do estado.', CHAO_Y, 'PlacaLitoral', 560, 245)
placa_grande(2250, 'Nossa história', 'Antes, a cidade se chamava Amarração, porque os pescadores amarravam aqui os seus barcos.', CHAO_Y, 'PlacaHistoria', 540, 235)
placa_grande(4200, 'O nome da cidade', 'Em 1935, Amarração passou a se chamar Luís Correia, em homenagem ao escritor e jornalista Luís de Moraes Correia, nascido aqui.', CHAO_Y, 'PlacaNome', 580, 280)
placa_grande(2880, 'Padroeira', 'A Igreja Matriz é de Nossa Senhora da Conceição, padroeira de Luís Correia. Sua construção começou em 1868 e terminou em 1879.', CHAO_Y, 'PlacaPadroeira', 580, 280)
placa_grande(5720, 'CRAS', 'CRAS – Centro de Referência de Assistência Social. Aqui as famílias encontram acolhimento, orientação e atividades para todas as idades.', CHAO_Y, 'PlacaCRASInfo', 600, 290)
placa_grande(6380, 'Lagoa do Sobradinho', 'A Lagoa do Sobradinho tem a maior extensão de águas doces do litoral do Piauí e é cercada por dunas douradas.', CHAO_Y, 'PlacaSobradinho', 560, 250)
placa_grande(10100, 'Praia do Coqueiro', 'Na Praia do Coqueiro, os ventos fortes atraem os kitesurfistas. Na maré baixa, aparece a barreira de corais.', CHAO_Y, 'PlacaCoqueiro', 560, 250)
placa_grande(12260, 'Árvore Penteada', 'A Árvore Penteada é um tamarindeiro às margens da PI-116, na Praia do Arrombado. O vento do mar penteou seus galhos para um lado só.', CHAO_Y, 'PlacaArvore', 600, 290)
placa_grande(13620, 'Patrimônio', 'Desde 2021, a Árvore Penteada é patrimônio histórico ambiental do Piauí e deve ser cuidada e protegida.', CHAO_Y, 'PlacaPatrimonio', 540, 240)
placa_grande(14320, 'APA Delta do Parnaíba', 'Luís Correia faz parte da APA Delta do Parnaíba, área protegida com manguezais, caranguejos e peixes-bois-marinhos.', CHAO_Y, 'PlacaAPA', 580, 270)
placa_grande(15620, 'Tartarugas', 'As praias do Coqueiro e do Arrombado são berçário de tartarugas marinhas. Cuidar da praia, sem lixo, ajuda os filhotes a chegar ao mar.', CHAO_Y, 'PlacaTartarugas', 600, 290)
placa_grande(16360, 'Encontro das águas', 'No Porto Amarração, na Praia de Atalaia, dá para ver o encontro do rio Igaraçu com o mar, com manguezais na margem do rio.', CHAO_Y, 'PlacaEncontro', 600, 280)

node('DicaTutorial', 'Placas', 'Label', props={
    'offset_left': 120.0, 'offset_top': 340.0, 'offset_right': 1220.0, 'offset_bottom': 490.0,
    'theme_override_colors/font_color': 'Color(1, 0.98, 0.88, 1)',
    'theme_override_colors/font_outline_color': 'Color(0.22, 0.11, 0.02, 1)',
    'theme_override_constants/outline_size': 8,
    'theme_override_font_sizes/font_size': 36,
    'text': '""', 'horizontal_alignment': 1, 'autowrap_mode': 3,
})

# ---------------- Falas do Zeca (lc_01..11) ----------------
node('FalasZeca', '.', 'Node2D')
VZ = S('res://scenes/VozGatilho.tscn')
for x, fala in [
    (300, 'lc_01'), (900, 'lc_02'), (3380, 'lc_03'), (4760, 'lc_04'), (6050, 'lc_05'),
    (8300, 'lc_06'), (10000, 'lc_07'), (12700, 'lc_08'), (14400, 'lc_09'), (15350, 'lc_10'),
    (16700, 'lc_11'),
]:
    node('Voz_' + fala, 'FalasZeca', inst=VZ, props={'position': v(x, CHAO_Y), 'fala': q(fala)})

# ---------------- Chegada ----------------
node('Chegada', '.', inst=S('res://scenes/Chegada.tscn'), props={'position': v(FIM_X - 280, CHAO_Y)})

node('ZonaAgua1', '.', 'Area2D', props={
    'position': v(FIM_X / 2.0, 1000), 'collision_layer': 16, 'collision_mask': 2,
    'script': ext_(SC('res://scripts/ZonaAgua.gd')),
})
node('CollisionShape2D', 'ZonaAgua1', 'CollisionShape2D', props={'shape': 'SubResource("%s")' % sub_rect(FIM_X + 2000, 160)})

node('Player', '.', inst=S('res://scenes/Player.tscn'), props={'position': v(220, CHAO_Y - 40)})
node('HUD', '.', inst=S('res://scenes/HUD.tscn'))

out = '[gd_scene load_steps=%d format=3]\n\n' % (len(ext) + len(subs) + 1)
for t, p, i in ext:
    out += '[ext_resource type="%s" path="%s" id="%s"]\n' % (t, p, i)
out += '\n' + '\n'.join(subs) + '\n' + '\n'.join(nodes)
dst = P + 'scenes/Fase2_LuisCorreia.tscn'
with open(dst, 'w', encoding='utf-8') as f:
    f.write(out)
print(f'Gerado {dst}: {len(nodes)} nós, {total_tesouros} tesouros!')
