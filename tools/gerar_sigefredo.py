# Gera scenes/Fase1_SigefredoPacheco.tscn
# Fase 1 — Sigefredo Pacheco (PI): "Serras, pinturas e a Cachoeira da Pedra Negra"
# Blueprint: /workspace/tdn/plano_sigefredo_pacheco.md (~17.000 px, 8 trechos, 13 placas, 10 falas sp_*).
# Uso: python3 tools/gerar_sigefredo.py
import os
from PIL import Image

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
CHAO_Y = 780
MEIO_Y = 630
ALTO_Y = 480
MIRANTE_Y = 300
POCO_Y = 1000
FIM_X = 17000

SIG = 'res://sprites/sigefredo/'
AMP = 'res://sprites/riacho_frio/amp/'
CR = 'res://sprites/cristalandia/'
COR = 'res://sprites/corrente/'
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
node('Fase1_SigefredoPacheco', None, 'Node2D', props={'script': ext_(SC('res://scripts/Fase1_Sigefredo.gd'))})

# ---------------- Fundos (full-bleed 1080p sem faixas no topo nem na base!) ----------------
node('ParallaxCeu', '.', 'Parallax2D', props={'z_index': -30, 'scroll_scale': v(0.1, 0), 'repeat_size': v(2560, 0), 'repeat_times': 4})
node('Sprite2D', 'ParallaxCeu', 'Sprite2D', props={'texture': ext_(T(SC2 + 'ceu.png')), 'centered': 'false', 'position': v(0, -240)})

# Fundos com bordas em degradê alfa: as cópias repetidas se sobrepõem e a emenda some.
from PIL import Image as _Image
import numpy as _np

def _fundo_suave(nome_arq, fade_esq, fade_dir, espelhar_dir=True):
    src = _Image.open(SIG.replace('res://', '') + nome_arq).convert('RGBA')
    a = _np.asarray(src).astype(_np.float32).copy()
    h, w = a.shape[:2]
    if fade_dir > 0 and espelhar_dir:
        # a borda direita passa a ser o espelho da borda esquerda: a cópia seguinte continua sem corte
        m = a[:, :fade_dir][:, ::-1]
        tt = _np.linspace(0.0, 1.0, fade_dir, dtype=_np.float32)[None, :, None]
        tt = tt * tt * (3 - 2 * tt)
        a[:, w - fade_dir:] = a[:, w - fade_dir:] * (1 - tt) + m * tt
    alfa = _np.ones(w, dtype=_np.float32)
    if fade_esq > 0:
        tt = _np.linspace(0.0, 1.0, fade_esq, dtype=_np.float32)
        alfa[:fade_esq] = tt * tt * (3 - 2 * tt)
    a[..., 3] = a[..., 3] * alfa[None, :]
    saida = SIG.replace('res://', '') + nome_arq.replace('.png', '_suave.png')
    _Image.fromarray(_np.clip(a, 0, 255).astype(_np.uint8), 'RGBA').save(saida)
    return SIG + nome_arq.replace('.png', '_suave.png')

FADE_FUNDO = 420  # px da textura (≈500 px na tela)
FUNDO_CIDADE = _fundo_suave('sig_fundo_cidade.png', FADE_FUNDO, FADE_FUNDO)
FUNDO_SERRA = _fundo_suave('sig_fundo_serra.png', FADE_FUNDO, FADE_FUNDO)
FUNDO_CACHOEIRA = _fundo_suave('sig_cachoeira_pedra_negra.png', 380, 0, espelhar_dir=False)
REPEAT_FUNDO = round(2400 * 1.18 - FADE_FUNDO * 1.18, 1)

# Fundo Cidade em Festa (cobre y=-140..1044)
node('ParallaxCidade', '.', 'Parallax2D', props={'z_index': -20, 'scroll_scale': v(0.28, 0.10), 'repeat_size': v(REPEAT_FUNDO, 0), 'repeat_times': 5})
node('Sprite2D', 'ParallaxCidade', 'Sprite2D', props={'texture': ext_(T(FUNDO_CIDADE)), 'centered': 'false', 'position': v(0, -140), 'scale': v(1.18, 1.48)})

# Fundo Serra e Chapadas (cobre y=-140..1044)
node('ParallaxSerra', '.', 'Parallax2D', props={'z_index': -19, 'scroll_scale': v(0.28, 0.10), 'repeat_size': v(REPEAT_FUNDO, 0), 'repeat_times': 5, 'modulate': 'Color(1, 1, 1, 0)'})
node('Sprite2D', 'ParallaxSerra', 'Sprite2D', props={'texture': ext_(T(FUNDO_SERRA)), 'centered': 'false', 'position': v(0, -140), 'scale': v(1.18, 1.48)})

# Fundo Cachoeira da Pedra Negra (trechos G–H)
node('CachoeiraFundo', '.', 'Sprite2D', props={
    'z_index': -18,
    'texture': ext_(T(FUNDO_CACHOEIRA)),
    'centered': 'false',
    'position': v(13500, 40),
    'scale': v(1.52, 1.32),
    'modulate': 'Color(1, 1, 1, 0)',
})

# Nuvens
node('Nuvens', '.', 'Node2D', props={'z_index': -15})
NUV = S('res://scenes/Nuvem.tscn')
for x, y in [(900, 90), (2600, 70), (4800, 110), (7200, 90), (9600, 50), (11800, 80), (14600, 60)]:
    node(nome('Nuvem'), 'Nuvens', inst=NUV, props={'position': v(x, y)})

# ---------------- Decoração de chão (plantada no solo) ----------------
node('Decoracao', '.', 'Node2D')

def prop(tex, x, y=CHAO_Y, alt=None, larg=None, z=-4, sink=8, flip=False, nm=None, parent='Decoracao'):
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
    return node(nm or nome('Prop'), parent, 'Sprite2D', props=props)

# --- A. Chegada (0–1600) ---
prop(COR + 'buriti.png', 150, CHAO_Y, alt=360, z=-6, sink=10)
prop(CR + 'afloramento_pequeno.png', 940, CHAO_Y, alt=135, z=-5, sink=10)
prop(CR + 'casas_esperanca.png', 1350, CHAO_Y, alt=295, z=-6, sink=8)

# --- B. Cidade em festa (1600–6500) ---
# Igreja Matriz de Nossa Senhora da Conceição
prop(SIG + 'sig_igreja_matriz.png', 2480, CHAO_Y, alt=620, z=-5, sink=12, nm='IgrejaMatriz')

# Bandeirolas dos festejos na praça
BAND = SC('res://scripts/Bandeirolas.gd')
CORES_FESTA = 'PackedColorArray(0.95, 0.28, 0.22, 1, 0.98, 0.82, 0.20, 1, 0.18, 0.58, 0.88, 1, 0.22, 0.68, 0.36, 1)'
for bx, bw in [(2020, 440), (2880, 460), (3920, 520), (5580, 540)]:
    node(nome('Bandeirolas'), 'Decoracao', 'Node2D', props={
        'position': v(bx, CHAO_Y - 360), 'script': ext_(BAND),
        'largura': str(bw), 'barriga': '46', 'cores': CORES_FESTA, 'z_index': -3,
    })

# Banda + Cavalgada + Barracas (3950..4520, sob a rota de cima!)
BM = SC('res://scripts/BandaMusico.gd')
node('Banda', 'Decoracao', 'Node2D', props={'position': v(3920, CHAO_Y), 'z_index': -3})
for dx, inst_nm, nm_m, bat, desl in [
    (0, 'Sanfoneiro', 'sanfoneiro', 2.0, 0.0),
    (100, 'Zabumbeiro', 'zabumbeiro', 2.0, 0.5),
    (190, 'Triangulo', 'triangulo', 1.0, 0.25),
]:
    w, h = tam(CR + f'banda/{nm_m}_0.png')
    e = 185.0 / float(h)
    node(inst_nm, 'Decoracao/Banda', 'Sprite2D', props={
        'position': v(dx, 0), 'scale': v(round(e, 4), round(e, 4)),
        'script': ext_(BM), 'nome': q(nm_m),
        'batidas_por_ciclo': str(bat), 'deslocamento': str(desl),
    })

prop(COR + 'cavalgada.png', 4350, CHAO_Y, alt=265, z=-4, sink=8, nm='Cavalgada')
prop(CR + 'barraca_artesanato.png', 4610, CHAO_Y, alt=230, z=-5, sink=6)
prop(CR + 'barraca_doces.png', 4770, CHAO_Y, alt=225, z=-5, sink=6)

# CRAS – Casa da Comunidade (5880 — totalmente livre de plataformas e placas sobrepostas!)
CRAS_X = 5920
# CRAS como cenário de FUNDO: um pouco menor (0.88) e com a calçada 44 px acima da
# linha do chão onde o Zeca anda, para ele passar claramente pela rua/grama NA FRENTE.
CRAS_ESC_FUNDO = 0.88
CRAS_RECUO = 44.0          # quanto a calçada do CRAS sobe em relação ao chão
CRAS_BASE_Y = CHAO_Y - CRAS_RECUO
CRAS_ALT = 445.0 * CRAS_ESC_FUNDO
cw, ch = tam(SIG + 'sig_cras.png')
ce = CRAS_ALT / float(ch)
cras_w = cw * ce
cras_x0 = round(CRAS_X - cras_w / 2.0, 1)
cras_y0 = round(CRAS_BASE_Y - CRAS_ALT + 10 * CRAS_ESC_FUNDO, 1)
node('CRAS', 'Decoracao', 'Sprite2D', props={
    'texture': ext_(T(SIG + 'sig_cras.png')),
    'centered': 'false',
    'z_index': -5,
    'position': v(cras_x0, cras_y0),
    'scale': v(round(ce, 4), round(ce, 4)),
})
node('PlacaCRAS', 'Decoracao/CRAS', 'Label', props={
    'offset_left': round(cw * 0.382),
    'offset_top': round(ch * 0.198),
    'offset_right': round(cw * 0.681),
    'offset_bottom': round(ch * 0.352),
    'text': q('CRAS\nCasa da Comunidade'),
    'horizontal_alignment': 1,
    'vertical_alignment': 1,
    'autowrap_mode': 2,
    'theme_override_colors/font_color': 'Color(0.14, 0.24, 0.42, 1)',
    'theme_override_colors/font_outline_color': 'Color(1, 0.98, 0.90, 1)',
    'theme_override_constants/outline_size': 4,
    'theme_override_font_sizes/font_size': 27,
})

# Em vez de continuar a calçada de ladrilhos para baixo (o Zeca parecia estar EM CIMA da calçada
# do CRAS), o vão entre a base do CRAS recuado e a grama da rua é preenchido com a própria
# grama/terra da rua (sig_chao_terra_alto), atrás do CRAS: o Zeca passa pela grama NA FRENTE.
node('CalcadaCRAS', 'Decoracao', 'Sprite2D', props={
    'texture': ext_(T(SIG + 'sig_chao_terra_alto.png')),
    'centered': 'false',
    'z_index': -6,
    'position': v(cras_x0, CHAO_Y - 42 - 22),
    'scale': v(0.5, 0.5),
    'region_enabled': 'true',
    'region_rect': 'Rect2(0, 0, %d, 400)' % int(cras_w * 2),
})

# --- C. Saída para a serra (6500–8500) ---
prop(AMP + 'gado_pastando.png', 7060, CHAO_Y, alt=205, z=-5, sink=10)
prop(CR + 'afloramento_pequeno.png', 7460, CHAO_Y, alt=130, z=-5, sink=10)
prop(SIG + 'sig_canteiro_mudas.png', 7980, CHAO_Y, alt=135, z=-4, sink=8, nm='CanteiroMudas1')
prop(SIG + 'sig_cajueiro_jovem.png', 8190, CHAO_Y, alt=255, z=-5, sink=10, nm='Cajueiro1')
prop(SIG + 'sig_cajueiro_jovem.png', 8390, CHAO_Y, alt=230, z=-5, sink=10, flip=True, nm='Cajueiro2')
prop(SIG + 'sig_degraus_serra.png', 8530, CHAO_Y, alt=205, z=-3, sink=12, nm='DegrausSerra1')

# --- D. Trilha da serra (8500–10900) ---
prop(CR + 'afloramento_pequeno.png', 8740, MEIO_Y, alt=125, z=-5, sink=10)
prop(CR + 'rocha.png', 10540, MEIO_Y, alt=120, z=-5, sink=10)

# --- E. Abrigo das pinturas rupestres (10900–12800) ---
prop(SIG + 'sig_abrigo_pinturas.png', 11960, MEIO_Y, larg=1160, z=-4, sink=14, nm='AbrigoPinturas')
node('LuzAbrigo', 'Decoracao', 'Polygon2D', props={
    'z_index': -3,
    'color': 'Color(1.0, 0.94, 0.72, 0.14)',
    'polygon': 'PackedVector2Array(11520, 120, 11880, 120, 12180, 630, 11640, 630)',
})
prop(CR + 'afloramento_grande.png', 12640, MEIO_Y, alt=170, z=-5, sink=10)

# --- F. Descida ao Bem Bom (12800–14100) ---
prop(SIG + 'sig_cajueiro_jovem.png', 12920, CHAO_Y, alt=260, z=-5, sink=10)
prop(SIG + 'sig_cajueiro_jovem.png', 13400, CHAO_Y, alt=270, z=-5, sink=10, flip=True)
prop(SIG + 'sig_degraus_serra.png', 13840, CHAO_Y, alt=195, z=-3, sink=12, nm='DegrausBemBom')

# --- G. Cachoeira da Pedra Negra (14050–16250) ---
# Paredão escuro sob a borda esquerda da cachoeira (evita chão flutuando sobre o poço!)
node('ParedaoEsqPoco', 'Decoracao', 'Polygon2D', props={
    'z_index': -3,
    'color': 'Color(0.22, 0.18, 0.16, 1)',
    'polygon': 'PackedVector2Array(13780, 660, 14325, 660, 14355, 1340, 13780, 1340)',
})
node('ParedaoDirPoco', 'Decoracao', 'Polygon2D', props={
    'z_index': -3,
    'color': 'Color(0.22, 0.18, 0.16, 1)',
    'polygon': 'PackedVector2Array(15880, 660, 16400, 660, 16400, 1340, 15850, 1340)',
})
# Escada de madeira descendo do topo (14290, 630) até o poço (14750, 995)
prop(SIG + 'sig_escada_poco.png', 14515, POCO_Y + 8, alt=395, z=-2, sink=8, nm='EscadaPoco')

# --- H. Chegada (16250–17000) ---
prop(SIG + 'sig_cajueiro_jovem.png', 16480, MEIO_Y, alt=245, z=-5, sink=10)

# ---------------- Pessoas animadas ----------------
node('Pessoas', '.', 'Node2D')
PA = SC('res://scripts/PessoaAnimada.gd')
def pessoa(nm_sp, x, y=CHAO_Y, alt=185, fps=3.5, fase=0.0, pasta=AMP, esq=False, anda=0.0):
    props = {
        'script': ext_(PA), 'position': v(x, y), 'pasta': q(pasta),
        'nome': q(nm_sp), 'altura': '%g' % alt, 'fps': '%g' % fps, 'z_index': -2,
    }
    if fase: props['fase'] = '%g' % fase
    if esq: props['olha_esquerda'] = 'true'
    if anda: props['anda'] = '%g' % anda
    node(nome('Pessoa'), 'Pessoas', 'Sprite2D', props=props)

# Festa na praça
pessoa('casal_forro', 3800, CHAO_Y, alt=195, fps=4.0, pasta=AMP)
pessoa('morador_c', 4500, CHAO_Y, alt=195, fps=3.2, fase=0.3, pasta=AMP, esq=True)

# CRAS – 3 pessoas animadas NA CALÇADA do CRAS (ao fundo, menores e mais altas que o Zeca)
pessoa('sig_crianca_oficina', 5620, CRAS_BASE_Y, alt=175 * CRAS_ESC_FUNDO, fps=3.4, fase=0.0, pasta=SIG)
pessoa('sig_assistente_social', 5910, CRAS_BASE_Y, alt=195 * CRAS_ESC_FUNDO, fps=3.0, fase=0.25, pasta=SIG)
pessoa('sig_idosa_banco', 6170, CRAS_BASE_Y, alt=175 * CRAS_ESC_FUNDO, fps=2.8, fase=0.5, pasta=SIG, esq=True)

# ---------------- Água (Riacho das Furnas + Poço da Cachoeira) ----------------
node('AguaVisual', '.', 'Node2D', props={'z_index': -1})
RIACHO_TRECHOS = [(8960, 9380), (9560, 9980), (10140, 10440)]
for i, (a, b) in enumerate(RIACHO_TRECHOS):
    node('RiachoFurnas%d' % (i + 1), 'AguaVisual', 'Sprite2D', props={
        'position': v(a - 40, 808), 'texture': ext_(T(SC2 + 'agua_tile.png')), 'centered': 'false',
        'region_enabled': 'true', 'region_rect': 'Rect2(0, 0, %d, 340)' % (b - a + 80),
    })

# Grande poço azul-esverdeado da Cachoeira da Pedra Negra (estendido atrás da base da escada!)
node('PocoCachoeiraAgua', 'AguaVisual', 'Sprite2D', props={
    'position': v(14260, 1020), 'texture': ext_(T(SC2 + 'agua_tile.png')), 'centered': 'false',
    'region_enabled': 'true', 'region_rect': 'Rect2(0, 0, 1700, 320)',
    'modulate': 'Color(0.75, 0.98, 1.0, 0.92)',
})

# ---------------- Terreno ----------------
node('Terreno', '.', 'Node2D')
CHAO = S('res://scenes/ChaoTerra.tscn')
CHAO_TEX = T(SC2 + 'chao_tile.png')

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

# A + B + C (0..8580 em y=780)
chao_span(-600, 8580, CHAO_Y, 'Chao')
# Entrada da serra (8520..8920 em y=630)
chao_span(8520, 8920, MEIO_Y, 'SerraEntrada')

# D. Rota baixa — beira do riacho das Furnas (y=780)
chao_span(8840, RIACHO_TRECHOS[0][0], CHAO_Y, 'MargemBaixa')
chao_span(RIACHO_TRECHOS[0][1], RIACHO_TRECHOS[1][0], CHAO_Y, 'MargemBaixa')
chao_span(RIACHO_TRECHOS[1][1], RIACHO_TRECHOS[2][0], CHAO_Y, 'MargemBaixa')
chao_span(RIACHO_TRECHOS[2][1], 10820, CHAO_Y, 'MargemBaixa')

def pedras_riacho(x, y=804):
    w, h = tam(SIG + 'sig_pedras_riacho.png')
    e = 260.0 / float(w)
    sw, sh = w * e, h * e
    nm = node(nome('PedrasRiacho'), 'Terreno', 'StaticBody2D', props={
        'position': v(x, y), 'collision_layer': 1, 'collision_mask': 6,
    })
    node('Sprite2D', 'Terreno/' + nm, 'Sprite2D', props={
        'texture': ext_(T(SIG + 'sig_pedras_riacho.png')), 'centered': 'false',
        'position': v(-sw / 2.0, -sh * 0.55), 'scale': v(round(e, 4), round(e, 4)),
    })
    node('CollisionShape2D', 'Terreno/' + nm, 'CollisionShape2D', props={
        'position': v(0, 6), 'shape': 'SubResource("%s")' % sub_rect(220, 26), 'one_way_collision': 'true',
    })

for a, b in RIACHO_TRECHOS:
    pedras_riacho((a + b) / 2.0, 804)

# Reconvergência e E. Abrigo das pinturas (10760..12850 em y=630)
chao_span(10760, 12850, MEIO_Y, 'AbrigoChao')

PLAT = S('res://scenes/PlataformaFlutuante.tscn')
def plat(x, y, pref='Plat'):
    node(nome(pref), 'Terreno', inst=PLAT, props={'position': v(x, y)})

plat(10500, 695, 'DegrauVolta')

# F. Descida ao Bem Bom (12800..13900 em y=780, depois sobe para o topo da cachoeira 13840..14320 em y=630)
chao_span(12800, 13900, CHAO_Y, 'BemBom')
chao_span(13840, 14320, MEIO_Y, 'TopoCachoeiraEsq')

# G. Cachoeira da Pedra Negra — base da escada + lajes molhadas + margem direita
chao_span(14580, 14920, POCO_Y, 'BaseEscada')
chao_span(15880, FIM_X + 600, MEIO_Y, 'TopoCachoeiraDir')

# Estende a terra dos paredões da cachoeira até abaixo da tela (sem retângulo escuro vazio embaixo).
# Usa sig_chao_terra_alto.png (chao_tile + cópia espelhada vertical), alinhado ao mesmo topo/x do chão
# original e desenhado ATRÁS dele (z=-2, na frente do polígono escuro z=-3): a textura continua sem emenda.
CHAO_ALTO = T(SIG + 'sig_chao_terra_alto.png')
def terra_abaixo(nm, x, largura_px, y_topo, y_base):
    node(nm, 'Terreno', 'Sprite2D', props={
        'texture': ext_(CHAO_ALTO), 'centered': 'false', 'z_index': -2,
        'position': v(x, y_topo), 'scale': v(0.5, 0.5),
        'region_enabled': 'true',
        'region_rect': 'Rect2(0, 0, %d, %d)' % (int(largura_px * 2), int((y_base - y_topo) * 2)),
    })

terra_abaixo('TerraParedaoEsq', 13840, 14355 - 13840, MEIO_Y - 42, 1400)
terra_abaixo('TerraParedaoDir', 15880, 16400 - 15880, MEIO_Y - 42, 1400)

# Degraus invisíveis de colisão alinhados à escada de madeira
for k in range(8):
    sx = 14310 + k * 54
    sy = 655 + k * 46
    nm = node('DegrauEscada%d' % (k + 1), 'Terreno', 'StaticBody2D', props={
        'position': v(sx, sy), 'collision_layer': 1, 'collision_mask': 6,
    })
    node('CollisionShape2D', 'Terreno/' + nm, 'CollisionShape2D', props={
        'position': v(0, 8), 'shape': 'SubResource("%s")' % sub_rect(96, 16), 'one_way_collision': 'true',
    })

def laje_molhada(x, y, larg=280):
    w, h = tam(SIG + 'sig_laje_molhada.png')
    e = larg / float(w)
    sw, sh = w * e, h * e
    nm = node(nome('LajeMolhada'), 'Terreno', 'StaticBody2D', props={
        'position': v(x, y), 'collision_layer': 1, 'collision_mask': 6,
    })
    node('Sprite2D', 'Terreno/' + nm, 'Sprite2D', props={
        'texture': ext_(T(SIG + 'sig_laje_molhada.png')), 'centered': 'false',
        'position': v(-sw / 2.0, -sh * 0.25), 'scale': v(round(e, 4), round(e, 4)),
    })
    node('CollisionShape2D', 'Terreno/' + nm, 'CollisionShape2D', props={
        'position': v(0, 10), 'shape': 'SubResource("%s")' % sub_rect(larg * 0.86, 22), 'one_way_collision': 'true',
    })

for lx, ly, lw in [
    (15090, 995, 290),
    (15420, 995, 290),
    (15680, 900, 250),
    (15460, 790, 240),
    (15720, 700, 250),
]:
    laje_molhada(lx, ly, lw)

# --- Plataformas (NENHUMA sobrepõe placas ou o CRAS!) ---
plat(1040, 600, 'PlatTut')
# B. Rota de cima sobre a festa/cavalgada (3900..4760)
# Telhado4 removido e Telhado2/3 puxados para a esquerda: nenhuma plataforma encosta nas placas
for x, y in [(3880, 560), (3980, 430), (4030, 340)]:
    plat(x, y, 'Telhado')
# C. Degrau para subir para a serra
plat(8390, 695, 'PlatSubida')

# D. Rota ALTA da serra (y=480 -> mirante y=340 -> volta para 630)
# LajeSerra2 afastada para a esquerda: antes ficava colada embaixo da ponta esquerda do mirante
for x, y in [(8900, 500), (8960, 420), (10020, 440), (10360, 520)]:
    plat(x, y, 'LajeSerra')

def mirante_plat(x, y):
    w, h = tam(SIG + 'sig_mirante_serra.png')
    e = 560.0 / float(w)
    sw, sh = w * e, h * e
    nm = node(nome('MiranteSerra'), 'Terreno', 'StaticBody2D', props={
        'position': v(x, y), 'collision_layer': 1, 'collision_mask': 6,
    })
    node('Sprite2D', 'Terreno/' + nm, 'Sprite2D', props={
        'texture': ext_(T(SIG + 'sig_mirante_serra.png')), 'centered': 'false',
        'position': v(-sw / 2.0, -sh * 0.42), 'scale': v(round(e, 4), round(e, 4)),
    })
    node('CollisionShape2D', 'Terreno/' + nm, 'CollisionShape2D', props={
        # topo do colisor na superfície plana de pedra (linha ~170 da textura), não na mureta
        'position': v(15, 38), 'shape': 'SubResource("%s")' % sub_rect(420, 28), 'one_way_collision': 'true',
    })

mirante_plat(9620, 340)

# E. Prateleira secreta alta no Abrigo das Pinturas (lateral esquerda -> topo da rocha, deixando as pinturas 100% visíveis!)
for x, y in [(11420, 480), (11660, 350), (11940, 240), (12340, 360)]:
    plat(x, y, 'PrateleiraAbrigo')

# Limites laterais
node('Limites', '.', 'StaticBody2D', props={'collision_layer': 1, 'collision_mask': 0})
r_lim = sub_rect(40, 4000)
node('ParedeEsq', 'Limites', 'CollisionShape2D', props={'position': v(-20, 400), 'shape': 'SubResource("%s")' % r_lim})
node('ParedeDir', 'Limites', 'CollisionShape2D', props={'position': v(FIM_X + 20, 400), 'shape': 'SubResource("%s")' % r_lim})

# ---------------- Tesouros (~60 no total) ----------------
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
    # A. Chegada
    (880, 700), (1100, 520), (1200, 520), (1500, 700),
    # B. Cidade + telhados
    (2160, 700), (2720, 700), (3980, 480), (4090, 350), (4140, 260), (4240, 300), (5760, 700),
    # C. Saída para a serra
    (6900, 700), (7240, 700), (7580, 700), (8480, 610),
    # D. Trilha da serra (alta + baixa)
    (9000, 420), (9300, 340), (9540, 260), (9700, 260), (10120, 360), (10460, 440),
    (9170, 700), (9770, 700), (10290, 700),
    # E. Abrigo das pinturas
    (11520, 400), (11760, 270), (12440, 280), (11820, 550), (12120, 550),
    # F. Descida ao Bem Bom
    (13020, 700), (13320, 700), (13680, 700),
    # G. Cachoeira
    (14450, 730), (15580, 720),
    # H. Chegada
    (16340, 550), (16540, 550),
]
for x, y in GEMAS:
    gema(x, y)

# Cajus (6)
for x, y in [(1400, 700), (8020, 680), (8190, 620), (8350, 650), (12920, 640), (16440, 540)]:
    tesouro_esp(x, y, SIG + 'sig_caju.png', 'Caju', 'Caju')

# Melancias (5)
for x, y in [(7080, 700), (7400, 700), (9040, 700), (9880, 700), (13220, 700)]:
    tesouro_esp(x, y, SIG + 'sig_melancia.png', 'Melancia', 'Melancia')

# Espigas de milho (3)
for x, y in [(6820, 700), (9470, 700), (10520, 700)]:
    tesouro_esp(x, y, AMP + 'milho.png', 'Milho verde', 'Milho')

# Ferraduras (3)
for x, y in [(4260, 700), (4460, 700), (4140, 200)]:
    tesouro_esp(x, y, 'res://sprites/items/ferradura.png', 'Ferradura', 'Ferradura')

# Pedrinhas pintadas no Abrigo das Pinturas (4)
for x, y in [(11940, 165), (12060, 165), (12180, 165), (11970, 540)]:
    tesouro_esp(x, y, SIG + 'sig_pedrinha_pintada.png', 'Pedrinha pintada', 'PedrinhaPintada')

# Gotinhas da Cachoeira da Pedra Negra (5)
for x, y in [(14820, 920), (15090, 915), (15420, 915), (15680, 820), (15720, 620)]:
    tesouro_esp(x, y, SIG + 'sig_gotinha.png', 'Gotinha da cachoeira', 'Gotinha')

# ---------------- Caixotes (100% longe de placas!) ----------------
node('Caixotes', '.', 'Node2D')
CAIX = S('res://scenes/Caixote.tscn')
for x, y, c in [
    (1520, 490, 'gema'),
    (6940, 490, 'cajuina'),
    (8760, 340, 'gema'),
    (10780, 340, 'rapadura'),
    (13460, 490, 'cajuina'),
]:
    node(nome('Caixote'), 'Caixotes', inst=CAIX, props={'position': v(x, y), 'content_type': q(c)})

# ---------------- Faísca ----------------
node('Faisca', '.', inst=S('res://scenes/Faisca.tscn'), props={'position': v(660, CHAO_Y)})

# ---------------- Checkpoints ----------------
node('Checkpoints', '.', 'Node2D')
CK = S('res://scenes/Checkpoint.tscn')
for x, y in [(6340, CHAO_Y), (10840, MEIO_Y), (13940, MEIO_Y)]:
    node(nome('Checkpoint'), 'Checkpoints', inst=CK, props={'position': v(x, y)})

# ---------------- Inimigos + Cabras Saltitantes ----------------
node('Inimigos', '.', 'Node2D')
for cena, x, y, extra in [
    ('InimigoTatu', 1480, CHAO_Y, {'patrol_distance': 110}),
    ('InimigoVespa', 8160, 560, {'patrol_range': 120}),
    ('InimigoSeriema', 8760, MEIO_Y, {'patrol_distance': 100}),
    ('InimigoTeju', 9480, CHAO_Y, {'patrol_distance': 90}),
    ('InimigoTatu', 11020, MEIO_Y, {'patrol_distance': 90}),
    ('InimigoSeriema', 12540, MEIO_Y, {'patrol_distance': 110}),
    ('InimigoTeju', 13260, CHAO_Y, {'patrol_distance': 120}),
]:
    props = {'position': v(x, y)}
    for kk, val in extra.items():
        props[kk] = '%g' % val
    node(nome(cena[7:]), 'Inimigos', inst=S('res://scenes/%s.tscn' % cena), props=props)

CABRA = S('res://scenes/CabraSaltitante.tscn')
node('Cabra1', 'Inimigos', inst=CABRA, props={'position': v(7020, CHAO_Y), 'patrol_distance': 180})
node('Cabra2', 'Inimigos', inst=CABRA, props={'position': v(7420, CHAO_Y), 'patrol_distance': 170})

# ---------------- 13 Placas educativas (espaçadas, sem nenhuma sobreposição!) ----------------
node('Placas', '.', 'Node2D', props={'z_index': -1})
PL = S('res://scenes/PlacaInfo.tscn')
PG = S('res://scenes/PlacaGrande.tscn')

def placa(x, txt, y=CHAO_Y, nm=None):
    node(nm or nome('Placa'), 'Placas', inst=PL, props={'position': v(x, y), 'texto': q(txt)})

def placa_grande(x, titulo, txt, y=CHAO_Y, nm=None, larg=560, alt=240):
    node(nm or nome('PlacaGrande'), 'Placas', inst=PG, props={
        'position': v(x, y), 'titulo': q(titulo), 'texto': q(txt),
        'largura': larg, 'altura': alt + 55,
    })

# 1. Bem-vindo (A)
placa(420, 'Bem-vindo a Sigefredo Pacheco!', CHAO_Y, 'PlacaBemVindo')
# 2. Nossa história (B — antes da igreja)
placa_grande(1860, 'Nossa história', 'Antes, este povoado se chamava Conceição. Depois recebeu o nome de Sigefredo Pacheco, médico e político nascido em Campo Maior.', CHAO_Y, 'PlacaHistoria', 580, 270)
# 3. Aniversário (B — depois da igreja)
placa_grande(2700, 'Aniversário', 'Sigefredo Pacheco foi desmembrado de Campo Maior. A cidade festeja seu aniversário em 29 de abril.', CHAO_Y, 'PlacaAniversario', 520, 235)
# 4. Padroeira (B)
placa_grande(3500, 'Padroeira', 'A padroeira de Sigefredo Pacheco é Nossa Senhora da Conceição. Os festejos dela acontecem no fim do ano.', CHAO_Y, 'PlacaPadroeira', 520, 240)
# 5. Dia do Vaqueiro (B — depois das barracas)
placa_grande(4660, 'Dia do Vaqueiro', 'Nos festejos da padroeira tem o Dia do Vaqueiro, com cavalgada pelas ruas da cidade.', CHAO_Y, 'PlacaVaqueiro', 500, 225)
# 6. CRAS (B — bem separada antes do prédio do CRAS)
placa_grande(5340, 'CRAS', 'CRAS – Centro de Referência de Assistência Social. Aqui as famílias encontram acolhimento, orientação e o Serviço de Convivência, com oficinas e atividades para todas as idades.', CHAO_Y, 'PlacaCRASInfo', 600, 305)
# 7. Terra que produz (C)
placa_grande(6660, 'Terra que produz', 'Em Sigefredo Pacheco se cria muito bode, ovelha, galinha e boi, e se planta milho, melancia, mandioca e feijão.', CHAO_Y, 'PlacaProducao', 560, 245)
# 8. Caju (C)
placa_grande(7740, 'Caju', 'A Prefeitura entregou 3 mil mudas de caju anão para os produtores da agricultura familiar.', CHAO_Y, 'PlacaCaju', 500, 220)
# 9. Pinturas nas pedras (E — Opção A neutra e honesta!)
placa_grande(11090, 'Pinturas nas pedras', 'Povos antigos deixaram pinturas nas pedras do Piauí. Elas são um tesouro que a gente respeita e preserva.', MEIO_Y, 'PlacaPinturas', 520, 245)
# 10. Cuidar da natureza (F)
placa_grande(13095, 'Cuidar da natureza', 'Sigefredo Pacheco recebeu o Selo A do ICMS Ecológico, prêmio para cidades que cuidam bem do meio ambiente.', CHAO_Y, 'PlacaNatureza', 400, 360)
# 11. Pedra Negra (F)
placa_grande(13585, 'Pedra Negra', 'A Cachoeira da Pedra Negra fica no povoado Bem Bom. Ela tem três quedas d\'água de uns 20 metros e um grande poço.', CHAO_Y, 'PlacaPedraNegra', 400, 400)
# 12. Guia (G — topo esquerdo, separada de Pedra Negra!)
placa_grande(14080, 'Guia', 'A Cachoeira da Pedra Negra está no Guia Cachoeiras do Piauí.', MEIO_Y, 'PlacaGuia', 440, 195)
# 13. De onde vem a água (G — topo direito)
placa_grande(16140, 'De onde vem a água', 'A cachoeira recebe águas de uma barragem no rio Jenipapo, que alimenta o riacho das Furnas.', MEIO_Y, 'PlacaAgua', 540, 235)

node('DicaTutorial', 'Placas', 'Label', props={
    'offset_left': 120.0, 'offset_top': 340.0, 'offset_right': 1220.0, 'offset_bottom': 490.0,
    'theme_override_colors/font_color': 'Color(1, 0.98, 0.88, 1)',
    'theme_override_colors/font_outline_color': 'Color(0.22, 0.11, 0.02, 1)',
    'theme_override_constants/outline_size': 8,
    'theme_override_font_sizes/font_size': 36,
    'text': '""', 'horizontal_alignment': 1, 'autowrap_mode': 3,
})

# ---------------- Falas do Zeca (gatilhos sp_*) ----------------
node('FalasZeca', '.', 'Node2D')
VZ = S('res://scenes/VozGatilho.tscn')
for x, y, fala in [
    (300, CHAO_Y, 'sp_inicio'),
    (2220, CHAO_Y, 'sp_igreja'),
    (4180, CHAO_Y, 'sp_cavalgada'),
    (5600, CHAO_Y, 'sp_cras'),
    (8000, CHAO_Y, 'sp_caju'),
    (9520, 340, 'sp_serra'),
    (11480, MEIO_Y, 'sp_pinturas'),
    (14020, MEIO_Y, 'sp_cachoeira'),
]:
    node('Voz_' + fala, 'FalasZeca', inst=VZ, props={'position': v(x, y), 'fala': q(fala)})

# ---------------- Chegada ----------------
node('BandeirolasChegada', 'Decoracao', 'Node2D', props={
    'position': v(FIM_X - 420, MEIO_Y - 300), 'script': ext_(BAND),
    'largura': '320', 'barriga': '40', 'cores': CORES_FESTA,
})
node('Chegada', '.', inst=S('res://scenes/Chegada.tscn'), props={'position': v(FIM_X - 280, MEIO_Y)})

# ---------------- ZonaAgua ----------------
for nm_z, a, b, zy in [
    ('ZonaAgua1', -1000, 14040, 960),
    ('ZonaAguaPoco', 14040, 16060, 1180),
    ('ZonaAgua2', 16060, FIM_X + 1000, 960),
]:
    node(nm_z, '.', 'Area2D', props={
        'position': v((a + b) / 2.0, zy), 'collision_layer': 16, 'collision_mask': 2,
        'script': ext_(SC('res://scripts/ZonaAgua.gd')),
    })
    node('CollisionShape2D', nm_z, 'CollisionShape2D', props={
        'shape': 'SubResource("%s")' % sub_rect(b - a, 160),
    })

# ---------------- Jogador e HUD ----------------
node('Player', '.', inst=S('res://scenes/Player.tscn'), props={'position': v(220, CHAO_Y - 40)})
node('HUD', '.', inst=S('res://scenes/HUD.tscn'))

out = '[gd_scene load_steps=%d format=3]\n\n' % (len(ext) + len(subs) + 1)
for t, p, i in ext:
    out += '[ext_resource type="%s" path="%s" id="%s"]\n' % (t, p, i)
out += '\n' + '\n'.join(subs) + '\n' + '\n'.join(nodes)

dst = P + 'scenes/Fase1_SigefredoPacheco.tscn'
with open(dst, 'w', encoding='utf-8') as f:
    f.write(out)
print(f'Gerado {dst}: {len(nodes)} nós, {total_tesouros} tesouros!')
