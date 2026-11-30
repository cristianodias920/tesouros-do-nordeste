# Gera scenes/Fase3_RiachoFrio.tscn (Fase 3 — Riacho Frio e Parnaguá: "Das águas frias à grande lagoa").
# Uso: python3 tools/gerar_fase3.py   (rodar na pasta do projeto)
# AMPLIADA (plano /workspace/tdn/plano_fase3_ampliada.md, aprovado em 29/11/2026). Percurso (x):
#  RIACHO FRIO 0–16700: A chegada 0–2000 | B centro, igreja e forró (rota de cima nos telhados) 2000–5200
#    | C São Benedito e memória afro-brasileira 5200–7600 | D sobe a chapada (gado, cata-vento) 7600–9880
#    | E SUBSOLO "corte da terra" 9880–13270 (arenito y1260, folhelho y1640, aquífero y2020; o Faísca espera no poço)
#    | F o Riacho Frio 13270–16000 | G portal para a ESTRADA 16450
#  PARNAGUÁ 18000–38500: H chegada | I vila antiga (telhados) | J caminho do Mocambo (serra) | K cais e pescadores
#    | L lagoa com ilha (canoa, piranhas) 29700–35700 | M margem viva | N chegada
# Sprites novos: sprites/riacho_frio/amp/ (provisórios de tools/fase3_placeholders.py; os finais do ChatGPT
# entram com o MESMO nome via tools/fase3_sprites.py ampliacao).
from PIL import Image
P = './'
CHAO_Y = 780
ALTO_Y = 480          # topo da chapada
MEIO_Y = 630          # degrau
RF_FIM = 16700
PORTAL_IDA_X = 16560
PA_INI = 18000
FIM_X = 38500
LAGOA_X0 = 29700
LAGOA_X1 = 35700
# subsolo (W0 = borda esquerda do poço)
W0 = 9880
SUB_X0 = W0 - 200     # zona do subsolo (linha de queda/câmera próprias): SUB_X0..SUB_X1
SUB_X1 = W0 + 3390    # 13270 = começo da margem do riacho
TETO_Y = 880          # fundo do teto de terra (ChaoTerra da chapada)
MESA_Y = -20          # topo do paredão à direita do poço (500 px acima da chapada)
E1_Y, E2_Y, E3_Y = 1260, 1640, 2020   # pisos dos 3 andares (corredores de 380 px)
AGUA_SUB_Y = 2080
FUNDO_SUB = 2200
ILHA_X0, ILHA_X1, ILHA_Y = 32350, 33050, 690

ext = []      # (tipo, path, id)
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

def ext_(i): return 'ExtResource("%s")' % i
AMP = 'res://sprites/riacho_frio/amp/'
CR = 'res://sprites/cristalandia/'
RF = 'res://sprites/riacho_frio/'
BUR = 'res://sprites/corrente/buriti.png'
def tam(tex):
    return Image.open(P + tex[6:]).size

# ---------------- raiz ----------------
node('Fase3_RiachoFrio', None, 'Node2D', props={'script': ext_(SC('res://scripts/Fase3.gd'))})

# ---------------- fundo (parallax) ----------------
node('ParallaxCeu', '.', 'Parallax2D', props={'z_index': -30, 'scroll_scale': v(0.1, 0), 'repeat_size': v(2560, 0), 'repeat_times': 4})
node('Sprite2D', 'ParallaxCeu', 'Sprite2D', props={'texture': ext_(T('res://sprites/scenery_v2/ceu.png')), 'centered': 'false', 'position': v(0, -200)})
node('ParallaxChapada', '.', 'Parallax2D', props={'z_index': -20, 'scroll_scale': v(0.3, 1), 'repeat_size': v(3840, 0), 'repeat_times': 3})
node('Sprite2D', 'ParallaxChapada', 'Sprite2D', props={'texture': ext_(T(CR + 'chapada_longe.png')), 'centered': 'false', 'position': v(0, 170)})
node('ParallaxCerrado', '.', 'Parallax2D', props={'z_index': -10, 'scroll_scale': v(0.6, 1), 'repeat_size': v(3840, 0), 'repeat_times': 3})
node('Sprite2D', 'ParallaxCerrado', 'Sprite2D', props={'texture': ext_(T(CR + 'cerrado_meio.png')), 'centered': 'false', 'position': v(0, 200)})
LW, LH = Image.open(P + 'sprites/riacho_frio/lagoa_fundo_larga.png').size
LE = 1.8
LS = 0.06
lag_c = (LAGOA_X0 - 900 + LAGOA_X1 + 600) / 2.0
node('ParallaxLagoa', '.', 'Parallax2D', props={'z_index': -9, 'scroll_scale': v(LS, 1)})
node('Sprite2D', 'ParallaxLagoa', 'Sprite2D', props={'texture': ext_(T(RF + 'lagoa_fundo_larga.png')), 'centered': 'false',
     'scale': v(LE, LE), 'position': v(round(LS * lag_c - LW * LE / 2), round(808 - 0.8 * LH * LE)), 'modulate': 'Color(1, 1, 1, 0)'})

# ---------------- HUD, Zeca e a estrada ----------------
node('HUD', '.', inst=S('res://scenes/HUD.tscn'))
node('Player', '.', inst=S('res://scenes/Player.tscn'), props={'position': v(120, CHAO_Y), 'cam_limit_left': 0, 'cam_limit_right': RF_FIM, 'cam_limit_bottom': 1000})
node('Estrada', '.', inst=S('res://scenes/Estrada.tscn'), props={'trecho': q('riacho_frio_parnagua')})

# ---------------- subsolo: fundo do "corte da terra" (atrás de tudo do mundo) ----------------
SFW, SFH = tam(AMP + 'subsolo_fundo.png')
SF_X0, SF_X1, SF_Y0 = SUB_X0 - 1400, SUB_X1 + 1500, 830
esc_sf = (FUNDO_SUB + 140 - SF_Y0) / SFH
node('SubsoloFundo', '.', 'Sprite2D', props={'z_index': -5, 'texture': ext_(T(AMP + 'subsolo_fundo.png')), 'centered': 'false',
     'position': v(SF_X0, SF_Y0), 'scale': v(esc_sf, esc_sf), 'region_enabled': 'true', 'texture_repeat': 2, 'modulate': 'Color(0.62, 0.56, 0.6, 1)',
     'region_rect': 'Rect2(0, 0, %d, %d)' % (round((SF_X1 - SF_X0) / esc_sf), SFH)})

# ---------------- decoração (atrás do chão) ----------------
node('Decoracao', '.', 'Node2D', props={'z_index': -3})
def deco(name, tex, x, base_y, escala=1.0, flip=False, parent='Decoracao', z=None, largura=None):
    w, h = tam(tex)
    if largura: escala = largura / w
    props = {'texture': ext_(T(tex)), 'centered': 'false',
             'position': v(round(x - w * escala / 2), round(base_y - h * escala)), 'scale': v(round(escala, 4), round(escala, 4))}
    if flip: props['flip_h'] = 'true'
    if z is not None: props['z_index'] = z
    node(name, parent, 'Sprite2D', props=props)
# A chegada
deco('BuritiA1', BUR, 1350, 770, 0.8)
# B centro: igreja, forró
deco('IgrejaPerpetuoSocorro', RF + 'igreja_amarela.png', 4080, 774, 0.62)
node('BandaForro', 'Decoracao', 'Node2D', props={'position': v(4650, 772)})
for nm_m, x_m, esc_m, ciclo_m, desl_m in [('sanfoneiro', -105, 0.98, 4.0, 0.0), ('zabumbeiro', 5, 0.92, 2.0, 0.5), ('triangulo', 110, 0.84, 1.0, 0.125)]:
    node(nm_m.capitalize(), 'Decoracao/BandaForro', 'Sprite2D', props={'position': v(x_m, 0), 'scale': v(esc_m, esc_m), 'script': ext_(SC('res://scripts/BandaMusico.gd')),
         'nome': q(nm_m), 'batidas_por_ciclo': ciclo_m, 'deslocamento': desl_m})
for i, (x0, w, bar, y0) in enumerate([(3700, 700, 60, 380), (4400, 800, 60, 400)]):
    node('Bandeirolas%d' % (i + 1), 'Decoracao', 'Node2D', props={'position': v(x0, y0), 'script': ext_(SC('res://scripts/Bandeirolas.gd')), 'largura': '%g' % w, 'barriga': '%g' % bar,
         'cores': 'PackedColorArray(0.9, 0.25, 0.2, 1, 0.98, 0.8, 0.2, 1, 0.2, 0.55, 0.3, 1, 0.2, 0.45, 0.85, 1, 0.95, 0.5, 0.75, 1)'})
# D chapada: gado e o poço com cata-vento
deco('GadoPastando', AMP + 'gado_pastando.png', 7950, MEIO_Y + 4, largura=430)
deco('PocoCataVento', AMP + 'poco_catavento.png', W0 - 160, ALTO_Y + 6, largura=320)
# F o Riacho Frio
deco('BuritiF1', BUR, 13950, 770, 0.85)
deco('BuritiF2', BUR, 14980, 770, 0.75, True)
deco('BuritiF3', BUR, 15640, 770, 0.8)
# H/I Parnaguá — vila
deco('BuritiP1', BUR, 18620, 770, 0.8, True)
deco('IgrejaLivramento', RF + 'igreja_azul.png', 20400, 774, 0.62)
# J Mocambo
deco('GadoSerra', AMP + 'gado_pastando.png', 25550, ALTO_Y + 4, largura=430, flip=True)
deco('CapelaMocambo', RF + 'capela_mocambo.png', 26900, 776, 0.55)
# K cais
deco('Cais', 'res://sprites/scenery_v2/plataforma.png', LAGOA_X0 - 130, 812, 0.45, z=1)
# M margem viva
deco('ViveiroMudas', AMP + 'viveiro_mudas.png', 35980, 778, largura=360)
deco('Jenipapeiro', AMP + 'jenipapeiro.png', 37150, 776, largura=300)
deco('BuritiM1', BUR, 36680, 770, 0.7, True)

# ---------------- gente animada (cada pessoa é um nó; nenhuma placa na frente) ----------------
node('Gente', '.', 'Node2D', props={'z_index': -2})
PESSOA = SC('res://scripts/PessoaAnimada.gd')
def pessoa(nm, x, y=CHAO_Y + 4, alt=190.0, fps=4.0, fase=0.0, anda=0.0, esq=False):
    props = {'position': v(x, y), 'script': ext_(PESSOA), 'nome': q(nm), 'altura': alt, 'fps': fps, 'fase': fase}
    if anda: props['anda'] = anda
    if esq: props['olha_esquerda'] = 'true'
    node(nome('Pessoa_' + nm), 'Gente', 'Sprite2D', props=props)
# B forró na praça (perto da banda)
pessoa('casal_forro', 4950, alt=200, fps=4.13)
# C procissão de São Benedito (anda devagar; longe das placas)
pessoa('devoto_a', 5350, alt=205, fps=3.0, anda=260)
pessoa('devoto_b', 5230, alt=195, fps=3.0, fase=0.4, anda=260)
pessoa('devoto_c', 5470, alt=150, fps=3.0, fase=0.8, anda=260)
# I moradores da vila (Parnaguá)
pessoa('morador_a', 22760, alt=190, fps=3.0)
pessoa('morador_b', 22900, alt=195, fps=3.5, fase=0.3, esq=True)
pessoa('morador_c', 23040, alt=200, fps=3.5, fase=0.6, esq=True)
# K pescadores
pessoa('pescador_a', 27800, alt=195, fps=2.5)
pessoa('pescador_b', 27940, alt=195, fps=3.0, esq=True)

# ---------------- água (riacho e lagoa) ----------------
RIACHOS = [(14000, 14250), (15050, 15300)]
node('RioVisual', '.', 'Node2D', props={'z_index': -1})
for i, (a, b) in enumerate(RIACHOS):
    node('Agua%d' % (i + 1), 'RioVisual', 'Sprite2D', props={'position': v(a - 50, 808), 'texture': ext_(T('res://sprites/scenery_v2/agua_tile.png')), 'centered': 'false',
         'region_enabled': 'true', 'region_rect': 'Rect2(0, 0, %d, 360)' % (b - a + 100)})
for i in range(6):
    node('Lagoa%d' % (i + 1), 'RioVisual', 'Sprite2D', props={'position': v(LAGOA_X0 - 50 + i * 1050, 808), 'texture': ext_(T('res://sprites/scenery_v2/agua_tile.png')), 'centered': 'false'})

# ---------------- terreno ----------------
node('Terreno', '.', 'Node2D')
CHAO = S('res://scenes/ChaoTerra.tscn')
CHAO_TEX = T('res://sprites/scenery_v2/chao_tile.png')
def chao_span(x0, x1, y=CHAO_Y, pref='Chao'):
    # pedaços de 1080 (ChaoTerra); a sobra vira um pedaço do tamanho exato (não invade o vizinho: água, poço do subsolo)
    x = x0
    while x + 1080 <= x1:
        node(nome(pref), 'Terreno', inst=CHAO, props={'position': v(x, y)})
        x += 1080
    if x1 - x > 1:
        w = x1 - x
        nm = node(nome(pref), 'Terreno', 'StaticBody2D', props={'position': v(x, y), 'collision_layer': 1, 'collision_mask': 6})
        node('Sprite2D', 'Terreno/' + nm, 'Sprite2D', props={'position': v(0, -42), 'scale': v(0.5, 0.5), 'texture': ext_(CHAO_TEX), 'centered': 'false',
             'region_enabled': 'true', 'texture_repeat': 2, 'region_rect': 'Rect2(0, 0, %d, 970)' % (w * 2)})
        node('CollisionShape2D', 'Terreno/' + nm, 'CollisionShape2D', props={'position': v(w / 2, 200), 'shape': 'SubResource("%s")' % sub_rect(w, 400)})
# Riacho Frio: chão, degrau e chapada (o chão de baixo para antes do subsolo)
chao_span(-1080, SUB_X0)
chao_span(7700, 8800, MEIO_Y, 'Degrau')
chao_span(8800, W0, ALTO_Y, 'Chapada')
# à direita do poço a chapada sobe num paredão (topo y=MESA_Y): não dá para pular por cima do poço; quem quer
# seguir desce pelo poço. Dois andares de ChaoTerra (o de baixo primeiro: o de cima cobre a grama dele).
chao_span(W0 + 180, W0 + 2940, MESA_Y + 380, 'TetoSubsolo')
chao_span(W0 + 180, W0 + 2940, MESA_Y, 'Paredao')
chao_span(SUB_X1, RIACHOS[0][0])
chao_span(RIACHOS[0][1], RIACHOS[1][0])
chao_span(RIACHOS[1][1], RF_FIM + 400)
# Parnaguá
chao_span(PA_INI - 400, LAGOA_X0)
chao_span(24000, 25900, MEIO_Y, 'SerraBaixa')
chao_span(24600, 25800, ALTO_Y, 'Serra')
chao_span(LAGOA_X1, FIM_X + 600)
PEDRA = S('res://scenes/PedraRio.tscn')
for a, b in RIACHOS:
    node(nome('Pedra'), 'Terreno', inst=PEDRA, props={'position': v((a + b) / 2, 830)})
PLAT = S('res://scenes/PlataformaFlutuante.tscn')
def plat(x, y, pref='Plat'):  # (x, y) = canto esquerdo/topo da tábua
    node(nome(pref), 'Terreno', inst=PLAT, props={'position': v(x, y)})
plat(1450, 560)
# B rota de cima: telhados e bandeirolas
for x, y in [(3900, 580), (4200, 430), (4530, 300), (4890, 430), (5250, 570)]:
    plat(x, y, 'Telhado')
# F galhos sobre o riacho (rota de cima)
plat(13990, 560, 'Galho'); plat(15030, 560, 'Galho')
# I telhados de Parnaguá
for x, y in [(20000, 580), (20250, 440), (20550, 320)]:
    plat(x, y, 'TelhadoP')
# L troncos boiando na lagoa
for x, y in [(30250, 600), (31150, 570), (33650, 600), (34650, 570)]:
    plat(x, y, 'Tronco')

# ---------------- subsolo (corpos próprios; o ChaoTerra tem 400 px de colisão e entraria nos corredores) ----------------
node('Subsolo', '.', 'Node2D')
CAMADAS = [(-400, 1450, AMP + 'laje_arenito.png'), (1450, 1830, AMP + 'laje_folhelho.png'), (1830, 2600, AMP + 'laje_aquifero.png')]
import random
def _borda_irregular(w, h, seed, passo=44, amp=7.0, canto=10):
    # contorno do bloco (sentido horário) com pontos a cada ~passo px, deslocados ±amp para dentro/fora,
    # cantos chanfrados: a rocha não parece um retângulo colado no fundo
    rnd = random.Random(seed)
    pts = []
    def lado(xa, ya, xb, yb, nx, ny):
        n = max(2, int(round(max(abs(xb - xa), abs(yb - ya)) / passo)))
        for k in range(n):
            f = k / n
            d = 0 if k == 0 else rnd.uniform(-amp, amp)
            pts.append((round(xa + (xb - xa) * f + nx * d, 1), round(ya + (yb - ya) * f + ny * d, 1)))
    c = min(canto, w / 4, h / 4)
    lado(c, 0, w - c, 0, 0, -1); lado(w - c, 0, w, c, 0, 0)
    lado(w, c, w, h - c, 1, 0); lado(w, h - c, w - c, h, 0, 0)
    lado(w - c, h, c, h, 0, 1); lado(c, h, 0, h - c, 0, 0)
    lado(0, h - c, 0, c, -1, 0); lado(0, c, c, 0, 0, 0)
    return pts
def _corta_faixa(pts, ya, yb):
    # Sutherland–Hodgman: parte do polígono entre ya <= y <= yb
    def corta(ps, dentro, cruza):
        out = []
        for i in range(len(ps)):
            p, q_ = ps[i], ps[(i + 1) % len(ps)]
            if dentro(p):
                out.append(p)
                if not dentro(q_): out.append(cruza(p, q_))
            elif dentro(q_):
                out.append(cruza(p, q_))
        return out
    def em_y(y0):
        return lambda p, q_: (p[0] + (q_[0] - p[0]) * (y0 - p[1]) / (q_[1] - p[1]), y0)
    ps = corta(pts, lambda p: p[1] >= ya, em_y(ya))
    return corta(ps, lambda p: p[1] <= yb, em_y(yb)) if ps else []
def _pva(pts):
    return 'PackedVector2Array(%s)' % ', '.join('%g, %g' % p for p in pts)
def rocha(x0, y0, x1, y1, pref='Rocha', one_way=False):
    nm = node(nome(pref), 'Subsolo', 'StaticBody2D', props={'position': v(x0, y0), 'collision_layer': 1, 'collision_mask': 6})
    props = {'position': v((x1 - x0) / 2, (y1 - y0) / 2), 'shape': 'SubResource("%s")' % sub_rect(x1 - x0, y1 - y0)}
    if one_way: props['one_way_collision'] = 'true'
    node('CollisionShape2D', 'Subsolo/' + nm, 'CollisionShape2D', props=props)
    w, h = x1 - x0, y1 - y0
    pts = _borda_irregular(w, h, seed=x0 * 7 + y0)
    # camadas de rocha (mesmas faixas de y em toda a fase): cada uma é um Polygon2D com a textura repetida
    for k, (a, b, tex) in enumerate(CAMADAS):
        ya, yb = max(a, y0) - y0, min(b, y1) - y0
        if yb <= ya: continue
        if a <= y0: ya = -20
        if b >= y1: yb = h + 20
        faixa = _corta_faixa(pts, ya, yb)
        if len(faixa) < 3: continue
        node('Camada%d' % k, 'Subsolo/' + nm, 'Polygon2D', props={'texture': ext_(T(tex)), 'texture_repeat': 2,
             'texture_offset': v(x0 % 256, y0 % 256), 'polygon': _pva(faixa)})
    # contorno de aquarela: sombra larga e suave + traço fino ondulado; luz na beirada de cima
    fech = pts + [pts[0]]
    node('Sombra', 'Subsolo/' + nm, 'Line2D', props={'points': _pva(fech), 'width': 16.0, 'default_color': 'Color(0.2, 0.12, 0.06, 0.22)', 'joint_mode': 2})
    node('Borda', 'Subsolo/' + nm, 'Line2D', props={'points': _pva(fech), 'width': 5.0, 'default_color': 'Color(0.3, 0.18, 0.09, 0.85)', 'joint_mode': 2})
    topo = [(px, py + 5) for px, py in pts if py < 12 and 6 < px < w - 6]
    if len(topo) >= 2:
        node('Luz', 'Subsolo/' + nm, 'Line2D', props={'points': _pva(topo), 'width': 4.0, 'default_color': 'Color(1, 0.92, 0.72, 0.35)', 'joint_mode': 2})
    return nm
# terra do corte (atrás, z -4): parede de terra no poço e na boca da subida, com a beirada de cima irregular
TCORTE = AMP + 'terra_corte.png'
def terra_corte(x0, y0, x1, y1, seed):
    rnd = random.Random(seed)
    topo = [(x0, y0 + 14)]
    x = x0
    while x < x1 - 30:
        x += rnd.uniform(26, 44)
        topo.append((round(min(x, x1), 1), round(y0 + rnd.uniform(0, 22), 1)))
    topo.append((x1, y0 + 14))
    pts = topo + [(x1, y1), (x0, y1)]
    node(nome('TerraCorte'), 'Subsolo', 'Polygon2D', props={'texture': ext_(T(TCORTE)), 'texture_repeat': 2, 'z_index': -4,
         'color': 'Color(0.72, 0.64, 0.62, 1)', 'polygon': _pva(pts)})
rocha(SF_X0, 1150, SUB_X0 + 40, FUNDO_SUB, 'RochaOeste')               # debaixo do chão da chapada (visto do subsolo)
rocha(SUB_X0, TETO_Y, W0, FUNDO_SUB, 'ParedePoco')                 # parede esquerda do poço
terra_corte(W0 - 20, ALTO_Y - 10, W0 + 200, E1_Y + 40, 11)           # parede do poço (vista de cima: um buraco na terra)
terra_corte(W0 + 2920, CHAO_Y - 6, SUB_X1 + 20, FUNDO_SUB, 12)       # boca da subida (perto da margem do riacho)
rocha(W0 + 180, TETO_Y - 90, W0 + 1190, TETO_Y + 40, 'TetoArenito')  # teto do E1 (debaixo do paredão)
rocha(W0, E1_Y, W0 + 840, FUNDO_SUB, 'PisoArenito')               # E1
rocha(W0 + 1190, TETO_Y - 90, W0 + 2520, E1_Y, 'TetoFolhelho')    # teto baixo do E2
rocha(W0 + 840, E2_Y, W0 + 1340, FUNDO_SUB, 'PisoFolhelho')       # E2 (antes das lajes)
rocha(W0 + 1740, E2_Y, W0 + 2040, FUNDO_SUB, 'PisoFolhelho')      # E2 (depois das lajes)
rocha(W0 + 2520, TETO_Y - 90, W0 + 2940, E2_Y, 'TetoAquifero')    # teto baixo do E3
for a, b in [(W0 + 2040, W0 + 2700), (W0 + 2850, SUB_X1)]:
    rocha(a, E3_Y, b, FUNDO_SUB, 'PisoAquifero')                  # E3 (com um poço d'água)
rocha(SUB_X1, CHAO_Y + 400, SF_X1, FUNDO_SUB, 'ParedeSaida')          # debaixo da margem e do riacho (sem fundo solto abaixo da água)
# lajes finas de folhelho por cima do vão (quebram)
LAJE = SC('res://scripts/LajeFragil.gd')
for i, x in enumerate([W0 + 1350, W0 + 1545]):
    node('LajeFragil%d' % (i + 1), 'Subsolo', 'StaticBody2D', props={'position': v(x, E2_Y), 'script': ext_(LAJE), 'largura': 185, 'textura': ext_(T(AMP + 'laje_folhelho.png'))})
# água parada do aquífero (vão das lajes e dois poços do E3): visual; a queda é pela linha queda_y()
for i, (a, b) in enumerate([(W0 + 1340, W0 + 1740), (W0 + 2700, W0 + 2850)]):
    node('AguaSubsolo%d' % (i + 1), 'Subsolo', 'Sprite2D', props={'texture': ext_(T(AMP + 'agua_subsolo.png')), 'centered': 'false', 'position': v(a, AGUA_SUB_Y - 12),
         'region_enabled': 'true', 'texture_repeat': 2, 'region_rect': 'Rect2(0, 0, %d, 90)' % (b - a), 'z_index': 2})
# degraus de raiz para subir até a margem do riacho
RW, RH = tam(AMP + 'raiz_degrau.png')
def raiz(x, y, w=200):
    nm = node(nome('Raiz'), 'Subsolo', 'StaticBody2D', props={'position': v(x, y), 'collision_layer': 1, 'collision_mask': 6})
    node('CollisionShape2D', 'Subsolo/' + nm, 'CollisionShape2D', props={'position': v(w / 2, 10), 'shape': 'SubResource("%s")' % sub_rect(w, 20), 'one_way_collision': 'true'})
    e = (w + 30) / RW
    node('Sprite2D', 'Subsolo/' + nm, 'Sprite2D', props={'texture': ext_(T(AMP + 'raiz_degrau.png')), 'centered': 'false', 'position': v(-15, -14), 'scale': v(round(e, 4), round(e, 4))})
SOBE = [(W0 + 2950 + 280 * ((k + 1) % 2), E3_Y - 125 * (k + 1)) for k in range(9)]   # largura 150, vão de 130 entre os lados   
for x, y in SOBE:
    raiz(x, y, 150)

node('Limites', '.', 'StaticBody2D', props={'collision_layer': 1, 'collision_mask': 0})
r = sub_rect(40, 6000)
node('ParedeEsq', 'Limites', 'CollisionShape2D', props={'position': v(-20, -200), 'shape': 'SubResource("%s")' % r})
node('ParedeRF', 'Limites', 'CollisionShape2D', props={'position': v(RF_FIM + 20, -200), 'shape': 'SubResource("%s")' % r})
node('ParedePA', 'Limites', 'CollisionShape2D', props={'position': v(PA_INI - 20, -200), 'shape': 'SubResource("%s")' % r})
node('ParedeDir', 'Limites', 'CollisionShape2D', props={'position': v(FIM_X + 20, -200), 'shape': 'SubResource("%s")' % r})

# ---------------- ilha da lagoa (desce da canoa, pega os tesouros, volta) ----------------
IW, IH = tam(AMP + 'ilha_lagoa.png')
ie = (ILHA_X1 - ILHA_X0 + 160) / IW
# chão da ilha (grama) a 72% da altura da arte. A árvore (parte de cima) fica atrás das placas (PlacaGrande fica em z -3);
# a base (areia + água) fica na frente da água da lagoa (z 4).
ICORTE = round(IH * 0.66)
for nm_i, y0_i, y1_i, z_i in [('IlhaArvore', 0, ICORTE, -4), ('IlhaVisual', ICORTE, IH, 4)]:
    node(nm_i, '.', 'Sprite2D', props={'texture': ext_(T(AMP + 'ilha_lagoa.png')), 'centered': 'false', 'z_index': z_i,
         'region_enabled': 'true', 'region_rect': 'Rect2(0, %d, %d, %d)' % (y0_i, IW, y1_i - y0_i),
         'position': v(ILHA_X0 - 80, round(ILHA_Y - IH * ie * 0.72 + y0_i * ie)), 'scale': v(round(ie, 4), round(ie, 4))})
node('Ilha', '.', 'StaticBody2D', props={'position': v(ILHA_X0, ILHA_Y), 'collision_layer': 1, 'collision_mask': 6})
node('CollisionShape2D', 'Ilha', 'CollisionShape2D', props={'position': v((ILHA_X1 - ILHA_X0) / 2, 15), 'shape': 'SubResource("%s")' % sub_rect(ILHA_X1 - ILHA_X0, 30), 'one_way_collision': 'true'})

# ---------------- tesouros ----------------
node('Tesouros', '.', 'Node2D')
GEMA = S('res://scenes/Gema.tscn')
def gema(x, y, parent='Tesouros', pref='Gema'):
    return node(nome(pref), parent, inst=GEMA, props={'position': v(x, y)})
def comida(x, y, tex, nm_txt, pref):
    return node(nome(pref), 'Tesouros', inst=GEMA, props={'position': v(x, y), 'textura': ext_(T(tex)), 'nome': q(nm_txt)})
GEMAS = [
    # A chegada
    (1050, 650), (1150, 610), (1250, 650), (1610, 480), (2250, 700),
    # B centro (rua) + rota dos telhados
    (2950, 700), (3450, 700), (4250, 700), (4050, 520), (4350, 370), (4680, 240), (5040, 370), (5400, 500),
    # C São Benedito
    (5800, 700), (6550, 700), (7600, 700),
    # D chapada
    (7800, 560), (8300, 560), (8850, 420), (9500, 420),
    # E subsolo: arenito, folhelho, aquífero e a subida
    (W0 + 60, E1_Y - 150), (W0 + 790, E1_Y - 170), (W0 + 1430, E2_Y - 90), (W0 + 1610, E2_Y - 90),
    (W0 + 3010, E3_Y - 60), (W0 + 2880, E3_Y - 90), (W0 + 3025, E3_Y - 125 * 4 - 70), (W0 + 3305, E3_Y - 125 * 7 - 70),
    # F o Riacho Frio (pedras e galhos)
    (14125, 650), (15180, 480), (15175, 650), (15700, 700),
    # Parnaguá — H/I vila e telhados
    (18700, 700), (19500, 700), (20150, 500), (20400, 360), (20700, 240), (22100, 700), (22600, 700), (23400, 700),
    # J serra e Mocambo
    (24200, 560), (24800, 420), (25400, 300), (25850, 560), (26500, 700),
    # K cais
    (27300, 700), (28200, 700),
    # L lagoa (com a canoa) + ilha
    (30000, 690), (30410, 510), (30800, 660), (31310, 480), (31800, 690), (32450, 640), (32700, 640), (32950, 640),
    (33810, 510), (34200, 660), (34810, 480), (35300, 690),
    # M margem e N chegada
    (36600, 700), (37600, 700), (38080, 650),
]
for x, y in GEMAS:
    gema(x, y)
for x, y in [(30650, 640), (32200, 690), (34000, 620)]:
    comida(x, y, RF + 'peixe_lagoa.png', 'Peixe da lagoa', 'PeixeLagoa')
for x, y in [(4900, 520), (8050, 470)]:
    comida(x, y, AMP + 'milho.png', 'Milho verde', 'Milho')
comida(W0 + 800, E1_Y - 10, AMP + 'pedra_arenito.png', 'Pedra de arenito', 'PedraArenito')
for x, y in [(37080, 610), (37230, 615)]:
    comida(x, y, AMP + 'jenipapo.png', 'Jenipapo', 'Jenipapo')

# ---------------- caixotes (longe das placas: corrige B1–B3) ----------------
node('Caixotes', '.', 'Node2D')
CAIX = S('res://scenes/Caixote.tscn')
# (27450) fica baixo de propósito: montado não passa por baixo -> dica de descer do Faísca
for x, y, c in [(1900, 485, 'gema'), (5650, 485, 'cajuina'), (8840, 185, 'gema'), (15400, 485, 'gema'),
                (19280, 485, 'gema'), (23190, 485, 'cajuina'), (27450, 545, 'gema'), (33000, 400, 'gema'), (36950, 485, 'rapadura')]:
    node(nome('Caixote'), 'Caixotes', inst=CAIX, props={'position': v(x, y), 'content_type': q(c)})

# ---------------- Faísca ----------------
node('Faisca', '.', inst=S('res://scenes/Faisca.tscn'), props={'position': v(760, CHAO_Y)})

# ---------------- canoa da lagoa ----------------
node('Canoa', '.', 'Node2D', props={'script': ext_(SC('res://scripts/Canoa.gd')), 'x0': LAGOA_X0, 'x1': LAGOA_X1, 'deck_y': CHAO_Y,
     'faisca_cais_x': LAGOA_X0 - 120, 'faisca_margem_x': LAGOA_X1 + 260})

# ---------------- portais (a estrada fica entre os dois) ----------------
PORT = S('res://scenes/Portal.tscn')
node('PortalEstrada', '.', inst=PORT, props={'position': v(PORTAL_IDA_X, CHAO_Y), 'rotulo': q('Estrada para Parnaguá')})
node('PortalChegada', '.', inst=PORT, props={'position': v(PA_INI + 170, CHAO_Y), 'rotulo': q('Chegada da estrada')})

# ---------------- checkpoints ----------------
node('Checkpoints', '.', 'Node2D')
CK = S('res://scenes/Checkpoint.tscn')
for x, y in [(2290, CHAO_Y), (7850, MEIO_Y), (W0 - 340, ALTO_Y), (W0 + 2900, E3_Y), (SUB_X1 + 30, CHAO_Y),
             (PA_INI + 400, CHAO_Y), (26750, CHAO_Y), (LAGOA_X0 - 280, CHAO_Y), (31000, CHAO_Y), (36160, CHAO_Y)]:
    node(nome('Checkpoint'), 'Checkpoints', inst=CK, props={'position': v(x, y)})

# ---------------- inimigos ----------------
node('Inimigos', '.', 'Node2D')
for cena, x, y, extra in [('InimigoTatu', 1800, CHAO_Y, {}), ('InimigoTeju', 6000, CHAO_Y, {'patrol_distance': 120}),
                          ('InimigoMorcego', W0 + 1600, E2_Y - 150, {'patrol_range': 100, 'wave_amplitude': 30}),
                          ('InimigoMorcego', W0 + 2420, E3_Y - 570, {'patrol_range': 100, 'wave_amplitude': 30}),
                          ('InimigoVespa', 14230, 400, {'patrol_range': 100}), ('InimigoCapivara', 15600, CHAO_Y, {'patrol_distance': 100}),
                          ('InimigoTatu', 21100 + 280, CHAO_Y, {'patrol_distance': 100}), ('InimigoSeriema', 24300, MEIO_Y, {'patrol_distance': 110}),
                          ('InimigoVespa', 26800, 380, {'patrol_range': 150}), ('InimigoTatu', 26300 + 300, CHAO_Y, {'patrol_distance': 90}),
                          ('InimigoCapivara', 37000 + 400, CHAO_Y, {'patrol_distance': 80})]:
    props = {'position': v(x, y)}
    for kk, val in extra.items(): props[kk] = '%g' % val
    node(nome(cena[7:]), 'Inimigos', inst=S('res://scenes/%s.tscn' % cena), props=props)
PIR = S('res://scenes/InimigoPiranha.tscn')
for i, (x, atr) in enumerate([(30600, 0.0), (31150 + 400, 1.1), (31950, 0.5), (33450, 1.5), (34100 + 300, 0.8), (35100, 0.3)]):
    node('Piranha%d' % (i + 1), 'Inimigos', inst=PIR, props={'position': v(x, 812), 'atraso': '%g' % atr})

# ---------------- placas (só fatos confirmados no plano) ----------------
node('Placas', '.', 'Node2D', props={'z_index': -1})
PL = S('res://scenes/PlacaInfo.tscn')
def placa(x, txt, y=CHAO_Y, nm=None):
    node(nm or nome('Placa'), 'Placas', inst=PL, props={'position': v(x, y), 'texto': q(txt)})
PG = S('res://scenes/PlacaGrande.tscn')
def placa_grande(x, titulo, txt, y=CHAO_Y, nm=None, larg=620, alt=250):
    node(nm or nome('PlacaGrande'), 'Placas', inst=PG, props={'position': v(x, y), 'titulo': q(titulo), 'texto': q(txt), 'largura': larg, 'altura': alt})
# Riacho Frio
placa(270, 'Bem-vindo a Riacho Frio')
placa_grande(2740, 'Riacho Frio', 'Riacho Frio virou município em 1994, desmembrado de Parnaguá. O aniversário da cidade é comemorado em 12 de dezembro.', nm='PlacaRiachoFrio', larg=640, alt=300)
placa_grande(3500, 'Dois padroeiros', 'A paróquia de Riacho Frio é de Nossa Senhora do Perpétuo Socorro e de São Benedito. O festejo é em junho; a festa de São Benedito, em outubro.', nm='PlacaPadroeiraRF', larg=640, alt=340)
placa_grande(6250, 'São Benedito', 'São Benedito foi um santo negro, filho de africanos. Em Riacho Frio, sua festa é feriado: 10 de outubro.', nm='PlacaSaoBenedito', larg=600, alt=270)
placa_grande(6950, 'Memória afro-brasileira', 'Os documentos da cidade contam que muitas famílias daqui descendem de africanos de Angola e do Congo. Essa história é orgulho de Riacho Frio.', nm='PlacaMemoriaAfro', larg=600, alt=340)
placa_grande(7497, 'Na Palmeira', 'O festejo de São Benedito é em junho.', nm='PlacaPalmeira', larg=340, alt=230)
placa_grande(8450, 'Terra de criação', 'Riacho Frio cria gado, ovelha, cabra e cavalo, e planta milho, feijão, arroz e mandioca. A vaquejada é tradição daqui.', y=MEIO_Y, nm='PlacaCriacao', larg=560, alt=270)
placa_grande(9200, 'Água de baixo da terra', 'A água da cidade vem de poços com cerca de 100 metros de fundura. Vamos ver por dentro da terra?', y=ALTO_Y, nm='PlacaPoco', larg=500, alt=262)
# subsolo (postes baixos: os corredores têm ~300 px)
def placa_sub(x, titulo, txt, y, nm, larg, alt):
    node(nm, 'Placas', inst=PG, props={'position': v(x, y), 'titulo': q(titulo), 'texto': q(txt), 'largura': larg, 'altura': alt, 'altura_postes': 30})
placa_sub(W0 + 440, 'Arenito', 'Arenito: rocha de areia com furinhos. A água da chuva entra e fica guardada nela.', E1_Y, 'PlacaArenito', 520, 230)
placa_sub(W0 + 1090, 'Folhelho', 'Folhelho: rocha em lâminas que quase não deixa a água passar.', E2_Y, 'PlacaFolhelho', 400, 260)
placa_sub(W0 + 1900, 'Água que corre', 'A água de baixo da terra também ajuda a manter os riachos e as nascentes.', E2_Y, 'PlacaNascentes', 400, 260)
placa_sub(W0 + 2370, 'Aquífero', 'Debaixo da chapada, as camadas de rocha da Bacia do Parnaíba guardam água. É ela que abastece Riacho Frio.', E3_Y, 'PlacaAquifero', 540, 260)
# F o riacho
placa_grande(13760, 'O Riacho Frio', 'A cidade nasceu à beira do Riacho Frio — o nome vem daqui.', nm='PlacaRiacho', larg=400, alt=220)
placa_grande(14650 + 0, 'Um nome antigo', 'Em 1729 já existia aqui a fazenda Riacho Frio de Cima, registrada numa carta de sesmaria.', nm='PlacaNomeAntigo', larg=560, alt=262)
placa_grande(15760, 'Águas de Riacho Frio', 'Além do Riacho Frio, passam por aqui os rios Gurguéia, Paraim e Fundo.', nm='PlacaAguasRF', larg=520, alt=230)
placa(16260, 'Caminho de Parnaguá', nm='PlacaCaminho')
# Parnaguá
placa_grande(18800, 'Parnaguá', 'Parnaguá: a segunda cidade mais antiga do Piauí. A primeira é Oeiras.', nm='PlacaParnagua', larg=560, alt=230)
placa_grande(19700, 'O nome', 'O nome Parnaguá vem do tupi: enseada de grande rio.', nm='PlacaNome', larg=440, alt=216)
placa_grande(21165, 'N. Sra. do Livramento', 'Padroeira de Parnaguá. A festa é no dia 8 de setembro.', nm='PlacaPadroeiraPA', larg=480, alt=210)
placa_grande(21815, 'Marquês de Paranaguá', 'Nasceu aqui, em 1821, João Lustosa da Cunha Paranaguá. Ele chegou a chefiar o governo do Brasil no tempo do Império.', nm='PlacaMarques', larg=640, alt=280)
placa(22380, 'Praça Marquês de Paranaguá', nm='PlacaPraca')
placa_grande(23630, 'Os primeiros povos', 'Antes da vila, nestas terras viviam povos originários, como os Acoroás, os Pimenteiras e os Cheréns.', nm='PlacaPovos', larg=620, alt=280)
placa_grande(25050, 'Gado e lavoura', 'Parnaguá cria muito gado e planta milho e feijão.', y=ALTO_Y, nm='PlacaGado', larg=460, alt=216)
placa_grande(26250, 'Capela do Mocambo', 'Aqui houve uma sesmaria antiga. Hoje a capela é um museu da história da cidade.', nm='PlacaMocambo', larg=560, alt=240)
placa_grande(28370, 'Pescadores da lagoa', 'A Colônia de Pescadores de Parnaguá existe desde 1982. Aqui, homens e mulheres vivem da pesca.', nm='PlacaPescadores', larg=600, alt=260)
placa_grande(29040, 'Lagoa de Parnaguá', 'Lagoa de Parnaguá — a maior lagoa do Piauí. Suas águas vêm do Rio Paraim.', nm='PlacaLagoa', larg=560, alt=230)
placa_grande(32660, 'Peixes da terra', 'Curimatã, piau, surubim e mandi são peixes nativos. Em 2025, filhotes deles foram soltos nas águas do sul do Piauí.', y=ILHA_Y, nm='PlacaPeixes', larg=480, alt=310)
placa_grande(36600 - 50, 'Margem viva', 'Nas margens da lagoa, sementes do Cerrado viram mudas para replantar as árvores.', nm='PlacaMargem', larg=520, alt=262)
placa_grande(37950 - 200, 'Lenda de Miridan', 'Diz a lenda que a lagoa nasceu das águas do Rio Paraim. É uma história antiga desta terra.', nm='PlacaMiridan', larg=520, alt=262)
node('DicaTutorial', 'Placas', 'Label', props={'offset_left': 380.0, 'offset_top': 330.0, 'offset_right': 1180.0, 'offset_bottom': 420.0,
     'theme_override_colors/font_color': 'Color(0.25, 0.13, 0.04, 1)', 'theme_override_colors/font_outline_color': 'Color(1, 0.96, 0.84, 1)',
     'theme_override_constants/outline_size': 8, 'theme_override_font_sizes/font_size': 30, 'text': '""', 'horizontal_alignment': 1, 'autowrap_mode': 3})

# ---------------- falas do Zeca (gatilhos) ----------------
node('FalasZeca', '.', 'Node2D')
VZ = S('res://scenes/VozGatilho.tscn')
for x, y, fala in [(3450, CHAO_Y, 'rf_festejo'), (6050, CHAO_Y, 'rf_sao_benedito'), (13600, CHAO_Y, 'rf_riacho'),
                   (20300, CHAO_Y, 'rf_igreja_livramento'), (21650, CHAO_Y, 'rf_marques'), (27700, CHAO_Y, 'rf_pescadores'),
                   (28900, CHAO_Y, 'rf_lagoa'), (ILHA_X0 + 60, ILHA_Y, 'rf_ilha')]:
    node('Voz_' + fala, 'FalasZeca', inst=VZ, props={'position': v(x, y), 'fala': q(fala)})

# ---------------- chegada ----------------
node('BandeirolasChegada', 'Decoracao', 'Node2D', props={'position': v(FIM_X - 400, CHAO_Y - 300), 'script': ext_(SC('res://scripts/Bandeirolas.gd')), 'largura': '300', 'barriga': '40',
     'cores': 'PackedColorArray(0.9, 0.25, 0.2, 1, 0.98, 0.8, 0.2, 1, 0.2, 0.55, 0.3, 1, 0.2, 0.45, 0.85, 1)'})
node('Chegada', '.', inst=S('res://scenes/Chegada.tscn'), props={'position': v(FIM_X - 300, CHAO_Y)})

# água (cair no rio/lagoa): dividida para não cobrir o subsolo
for nm_z, a, b in [('ZonaAgua', -2000, SUB_X0 - 20), ('ZonaAgua2', SUB_X1 + 20, FIM_X + 2000)]:
    node(nm_z, '.', 'Area2D', props={'position': v((a + b) / 2, 960), 'collision_layer': 16, 'collision_mask': 2, 'script': ext_(SC('res://scripts/ZonaAgua.gd'))})
    node('CollisionShape2D', nm_z, 'CollisionShape2D', props={'shape': 'SubResource("%s")' % sub_rect(b - a, 160)})

out = '[gd_scene load_steps=%d format=3]\n\n' % (len(ext) + len(subs) + 1)
for t, p, i in ext:
    out += '[ext_resource type="%s" path="%s" id="%s"]\n' % (t, p, i)
out += '\n' + '\n'.join(subs) + '\n' + '\n'.join(nodes)
open(P + 'scenes/Fase3_RiachoFrio.tscn', 'w').write(out)
print('ok', len(nodes), 'nós')
