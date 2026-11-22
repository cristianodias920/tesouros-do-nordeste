# Gera scenes/Fase3_RiachoFrio.tscn (Fase 3 — Riacho Frio e Parnaguá: "Das águas frias à grande lagoa").
# Uso: python3 tools/gerar_fase3.py   (rodar na pasta do projeto)
# Percurso (x):  RIACHO FRIO 0–7900: chegada 0–2600 | centro e festejo 2600–5600 | o riacho 5600–7900 -> PORTAL para a ESTRADA
#                (trecho de estrada em vista de cima: scenes/Estrada.tscn, configurado em scripts/EstradaTrechos.gd)
#                PARNAGUÁ 10000–21800: centro 10000–13600 | cais e lagoa 13600–19700 (canoa, piranhas) | margem e chegada 19700–21800
from PIL import Image
P = './'
CHAO_Y = 780
ALTO_Y = 480          # topo da chapada
FIM_X = 21800
RF_FIM = 7900
PA_INI = 10000
LAGOA_X0 = 14700
LAGOA_X1 = 19700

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


# ---------------- raiz ----------------
node('Fase3_RiachoFrio', None, 'Node2D', props={'script': 'ExtResource("%s")' % SC('res://scripts/Fase3.gd')})

# ---------------- fundo (parallax) ----------------
node('ParallaxCeu', '.', 'Parallax2D', props={'z_index': -30, 'scroll_scale': v(0.1, 0), 'repeat_size': v(2560, 0), 'repeat_times': 4})
node('Sprite2D', 'ParallaxCeu', 'Sprite2D', props={'texture': 'ExtResource("%s")' % T('res://sprites/scenery_v2/ceu.png'), 'centered': 'false', 'position': v(0, -200)})
node('ParallaxChapada', '.', 'Parallax2D', props={'z_index': -20, 'scroll_scale': v(0.3, 1), 'repeat_size': v(3840, 0), 'repeat_times': 3})
node('Sprite2D', 'ParallaxChapada', 'Sprite2D', props={'texture': 'ExtResource("%s")' % T('res://sprites/cristalandia/chapada_longe.png'), 'centered': 'false', 'position': v(0, 170)})
node('ParallaxCerrado', '.', 'Parallax2D', props={'z_index': -10, 'scroll_scale': v(0.6, 1), 'repeat_size': v(3840, 0), 'repeat_times': 3})
node('Sprite2D', 'ParallaxCerrado', 'Sprite2D', props={'texture': 'ExtResource("%s")' % T('res://sprites/cristalandia/cerrado_meio.png'), 'centered': 'false', 'position': v(0, 200)})
# Lagoa de Parnaguá ao fundo (aparece aos poucos no trecho da lagoa; Fase3.gd faz o fade)
LW, LH = Image.open(P + 'sprites/riacho_frio/lagoa_fundo_larga.png').size
LE = 1.8
LS = 0.06
lag_c = (LAGOA_X0 - 900 + LAGOA_X1 + 600) / 2.0
node('ParallaxLagoa', '.', 'Parallax2D', props={'z_index': -9, 'scroll_scale': v(LS, 1)})
node('Sprite2D', 'ParallaxLagoa', 'Sprite2D', props={'texture': 'ExtResource("%s")' % T('res://sprites/riacho_frio/lagoa_fundo_larga.png'), 'centered': 'false',
     'scale': v(LE, LE), 'position': v(round(LS * lag_c - LW * LE / 2), round(808 - 0.8 * LH * LE)), 'modulate': 'Color(1, 1, 1, 0)'})

# ---------------- HUD, Zeca e a estrada ----------------
node('HUD', '.', inst=S('res://scenes/HUD.tscn'))
node('Player', '.', inst=S('res://scenes/Player.tscn'), props={'position': v(120, CHAO_Y), 'cam_limit_left': 0, 'cam_limit_right': RF_FIM, 'cam_limit_bottom': 1000})
node('Estrada', '.', inst=S('res://scenes/Estrada.tscn'), props={'trecho': q('riacho_frio_parnagua')})

# ---------------- decoração (atrás do chão) ----------------
node('Decoracao', '.', 'Node2D', props={'z_index': -3})
def deco(name, tex, x, base_y, escala=1.0, flip=False, parent='Decoracao', z=None):
    w, h = Image.open(P + tex[6:]).size
    props = {'texture': 'ExtResource("%s")' % T(tex), 'centered': 'false',
             'position': v(round(x - w * escala / 2), round(base_y - h * escala)), 'scale': v(escala, escala)}
    if flip: props['flip_h'] = 'true'
    if z is not None: props['z_index'] = z
    node(name, parent, 'Sprite2D', props=props)
CR = 'res://sprites/cristalandia/'
RF = 'res://sprites/riacho_frio/'
BUR = 'res://sprites/corrente/buriti.png'
# Riacho Frio — chegada
deco('BuritiA1', BUR, 1350, 770, 0.8)
# centro e festejo de N. Sra. do Perpétuo Socorro (junho)
deco('IgrejaPerpetuoSocorro', RF + 'igreja_amarela.png', 3800, 774, 0.62)
node('BandaForro', 'Decoracao', 'Node2D', props={'position': v(4350, 772)})
for nm_m, x_m, esc_m, ciclo_m, desl_m in [('sanfoneiro', -105, 0.98, 4.0, 0.0), ('zabumbeiro', 5, 0.92, 2.0, 0.5), ('triangulo', 110, 0.84, 1.0, 0.125)]:
    node(nm_m.capitalize(), 'Decoracao/BandaForro', 'Sprite2D', props={'position': v(x_m, 0), 'scale': v(esc_m, esc_m), 'script': 'ExtResource("%s")' % SC('res://scripts/BandaMusico.gd'),
         'nome': q(nm_m), 'batidas_por_ciclo': ciclo_m, 'deslocamento': desl_m})
for i, (x0, w, bar, y0) in enumerate([(3150, 1100, 70, 380), (4250, 800, 60, 400)]):
    node('Bandeirolas%d' % (i + 1), 'Decoracao', 'Node2D', props={'position': v(x0, y0), 'script': 'ExtResource("%s")' % SC('res://scripts/Bandeirolas.gd'), 'largura': '%g' % w, 'barriga': '%g' % bar,
         'cores': 'PackedColorArray(0.9, 0.25, 0.2, 1, 0.98, 0.8, 0.2, 1, 0.2, 0.55, 0.3, 1, 0.2, 0.45, 0.85, 1, 0.95, 0.5, 0.75, 1)'})
deco('GenteAcenando', CR + 'gente_acenando.png', 5700, 772, 0.8)
# o riacho
deco('BuritiC1', BUR, 6080, 770, 0.85)
deco('BuritiC2', BUR, 7330, 770, 0.75, True)
# Parnaguá — centro histórico
deco('BuritiP1', BUR, 10620, 770, 0.8, True)
deco('IgrejaLivramento', RF + 'igreja_azul.png', 12000, 774, 0.62)
deco('GenteAcenandoP', CR + 'gente_acenando.png', 11480, 772, 0.75, True)
deco('CapelaMocambo', RF + 'capela_mocambo.png', 13330, 776, 0.55)
# cais da lagoa (tábuas) e margem oposta
deco('Cais', 'res://sprites/scenery_v2/plataforma.png', LAGOA_X0 - 130, 812, 0.45, z=1)
deco('BuritiM1', BUR, 20250, 770, 0.8)

# ---------------- água (riacho e lagoa) ----------------
node('RioVisual', '.', 'Node2D', props={'z_index': -1})
for i, x in enumerate([6150]):
    node('Agua%d' % (i + 1), 'RioVisual', 'Sprite2D', props={'position': v(x, 808), 'texture': 'ExtResource("%s")' % T('res://sprites/scenery_v2/agua_tile.png'), 'centered': 'false'})
for i in range(5):
    node('Lagoa%d' % (i + 1), 'RioVisual', 'Sprite2D', props={'position': v(LAGOA_X0 - 50 + i * 1050, 808), 'texture': 'ExtResource("%s")' % T('res://sprites/scenery_v2/agua_tile.png'), 'centered': 'false'})

# ---------------- terreno ----------------
node('Terreno', '.', 'Node2D')
CHAO = S('res://scenes/ChaoTerra.tscn')
def chao_span(x0, x1, y=CHAO_Y, pref='Chao'):
    x = x0
    while x < x1:
        xx = min(x, x1 - 1080)
        node(nome(pref), 'Terreno', inst=CHAO, props={'position': v(xx, y)})
        x += 1080
chao_span(-1080, 6200)
chao_span(6500, 6900)
chao_span(7200, RF_FIM + 400)
chao_span(PA_INI - 400, LAGOA_X0)
chao_span(LAGOA_X1, FIM_X + 600)
PEDRA = S('res://scenes/PedraRio.tscn')
for x in [6350, 7050]:
    node(nome('Pedra'), 'Terreno', inst=PEDRA, props={'position': v(x, 830)})
PLAT = S('res://scenes/PlataformaFlutuante.tscn')
def plat(x, y, pref='Plat'):  # (x, y) = canto esquerdo/topo da tábua
    node(nome(pref), 'Terreno', inst=PLAT, props={'position': v(x, y)})
plat(1450, 560)
plat(6600, 560)
plat(12250, 560)
# troncos boiando na lagoa (alcança com um pulo da canoa)
for x, y in [(15250, 600), (16350, 570), (17450, 600), (18550, 570)]:
    plat(x, y, 'Tronco')
node('Limites', '.', 'StaticBody2D', props={'collision_layer': 1, 'collision_mask': 0})
r = sub_rect(40, 4000)
node('ParedeEsq', 'Limites', 'CollisionShape2D', props={'position': v(-20, -200), 'shape': 'SubResource("%s")' % r})
node('ParedeRF', 'Limites', 'CollisionShape2D', props={'position': v(RF_FIM + 20, -200), 'shape': 'SubResource("%s")' % r})
node('ParedePA', 'Limites', 'CollisionShape2D', props={'position': v(PA_INI - 20, -200), 'shape': 'SubResource("%s")' % r})
node('ParedeDir', 'Limites', 'CollisionShape2D', props={'position': v(FIM_X + 20, -200), 'shape': 'SubResource("%s")' % r})

# ---------------- tesouros ----------------
node('Tesouros', '.', 'Node2D')
GEMA = S('res://scenes/Gema.tscn')
def gema(x, y, parent='Tesouros', pref='Gema'):
    return node(nome(pref), parent, inst=GEMA, props={'position': v(x, y)})
def comida(x, y, tex, nm_txt, pref):
    return node(nome(pref), 'Tesouros', inst=GEMA, props={'position': v(x, y), 'textura': 'ExtResource("%s")' % T(tex), 'nome': q(nm_txt)})
# Riacho Frio — chegada (5 + caixote)
for x, y in [(1050, 650), (1150, 610), (1250, 650), (1610, 480), (2250, 700)]:
    gema(x, y)
# centro e festejo (7)
for x, y in [(3000, 690), (3300, 690), (3600, 690), (4050, 690), (4650, 690), (4850, 620), (5250, 690)]:
    gema(x, y)
# o riacho (4)
for x, y in [(6350, 610), (6700, 690), (6760, 480), (7050, 610)]:
    gema(x, y)
# Parnaguá — centro (8 + 2 caixotes)
for x, y in [(10750, 690), (11050, 640), (11300, 690), (11700, 690), (12410, 480), (12650, 690), (12900, 640), (13550, 690)]:
    gema(x, y)
# lagoa (10 + 3 peixes)
for x, y in [(15000, 690), (15410, 510), (15800, 660), (16510, 480), (16750, 690), (17610, 510), (18050, 660), (18710, 480), (19050, 620), (19350, 690)]:
    gema(x, y)
for x, y in [(15650, 640), (17150, 620), (18900, 680)]:
    comida(x, y, RF + 'peixe_lagoa.png', 'Peixe da lagoa', 'PeixeLagoa')
# margem e chegada (4)
for x, y in [(20100, 690), (20700, 690), (21000, 640), (21300, 690)]:
    gema(x, y)

# ---------------- caixotes ----------------
node('Caixotes', '.', 'Node2D')
CAIX = S('res://scenes/Caixote.tscn')
# (13060) fica baixa de propósito: montado não passa por baixo -> dica de descer do Faísca
for x, y, c in [(2000, 485, 'gema'), (4150, 485, 'cajuina'), (11900, 485, 'gema'), (13060, 545, 'gema'), (20450, 485, 'rapadura')]:
    node(nome('Caixote'), 'Caixotes', inst=CAIX, props={'position': v(x, y), 'content_type': q(c)})

# ---------------- Faísca ----------------
node('Faisca', '.', inst=S('res://scenes/Faisca.tscn'), props={'position': v(760, CHAO_Y)})

# ---------------- canoa da lagoa ----------------
node('Canoa', '.', 'Node2D', props={'script': 'ExtResource("%s")' % SC('res://scripts/Canoa.gd'), 'x0': LAGOA_X0, 'x1': LAGOA_X1, 'deck_y': CHAO_Y,
     'faisca_cais_x': LAGOA_X0 - 120, 'faisca_margem_x': LAGOA_X1 + 260})

# ---------------- portais (a estrada fica entre os dois) ----------------
PORT = S('res://scenes/Portal.tscn')
node('PortalEstrada', '.', inst=PORT, props={'position': v(7650, CHAO_Y), 'rotulo': q('Estrada para Parnaguá')})
node('PortalChegada', '.', inst=PORT, props={'position': v(PA_INI + 170, CHAO_Y), 'rotulo': q('Chegada da estrada')})

# ---------------- checkpoints ----------------
node('Checkpoints', '.', 'Node2D')
CK = S('res://scenes/Checkpoint.tscn')
for x, y in [(2290, CHAO_Y), (5450, CHAO_Y), (PA_INI + 400, CHAO_Y), (12760, CHAO_Y), (LAGOA_X0 - 280, CHAO_Y), (17100, CHAO_Y)]:
    node(nome('Checkpoint'), 'Checkpoints', inst=CK, props={'position': v(x, y)})

# ---------------- inimigos ----------------
node('Inimigos', '.', 'Node2D')
for cena, x, y, extra in [('InimigoTatu', 1800, CHAO_Y, {}), ('InimigoTeju', 5950, CHAO_Y, {'patrol_distance': 120}),
                          ('InimigoVespa', 6750, 400, {'patrol_range': 140}), ('InimigoCapivara', 7450, CHAO_Y, {'patrol_distance': 100}),
                          ('InimigoTatu', 11150, CHAO_Y, {'patrol_distance': 140}), ('InimigoVespa', 12600, 400, {'patrol_range': 150}),
                          ('InimigoSeriema', 12950, CHAO_Y, {'patrol_distance': 110})]:
    props = {'position': v(x, y)}
    for kk, val in extra.items(): props[kk] = '%g' % val
    node(nome(cena[7:]), 'Inimigos', inst=S('res://scenes/%s.tscn' % cena), props=props)
PIR = S('res://scenes/InimigoPiranha.tscn')
for i, (x, atr) in enumerate([(15600, 0.0), (16150, 1.1), (16950, 0.5), (17950, 1.5), (18800, 0.8)]):
    node('Piranha%d' % (i + 1), 'Inimigos', inst=PIR, props={'position': v(x, 812), 'atraso': '%g' % atr})

# ---------------- placas (só fatos confirmados no plano) ----------------
node('Placas', '.', 'Node2D', props={'z_index': -1})
PL = S('res://scenes/PlacaInfo.tscn')
def placa(x, txt, y=CHAO_Y, nm=None):
    node(nm or nome('Placa'), 'Placas', inst=PL, props={'position': v(x, y), 'texto': q(txt)})
PG = S('res://scenes/PlacaGrande.tscn')
def placa_grande(x, titulo, txt, y=CHAO_Y, nm=None, larg=620, alt=250):
    node(nm or nome('PlacaGrande'), 'Placas', inst=PG, props={'position': v(x, y), 'titulo': q(titulo), 'texto': q(txt), 'largura': larg, 'altura': alt})
placa(270, 'Bem-vindo a Riacho Frio')
placa_grande(2740, 'Riacho Frio', 'Riacho Frio virou município em 1994, desmembrado de Parnaguá. O aniversário da cidade é comemorado em 12 de dezembro.', nm='PlacaRiachoFrio', larg=640, alt=300)
placa_grande(3500, 'N. Sra. do Perpétuo Socorro', 'Padroeira de Riacho Frio. O festejo é em junho.', nm='PlacaPadroeiraRF', larg=630, alt=210)
placa_grande(5000, 'Memória quilombola', 'Esta terra tem memória de quilombos. Riacho Frio virou município em 1994, mas a história da gente daqui é bem mais antiga.', nm='PlacaQuilombo', larg=640, alt=300)
placa_grande(6000, 'O Riacho Frio', 'A cidade nasceu à beira do Riacho Frio — o nome vem daqui.', nm='PlacaRiacho', larg=480, alt=210)
placa(7330, 'Caminho de Parnaguá', nm='PlacaCaminho')
placa_grande(10800, 'Parnaguá', 'Parnaguá: a segunda cidade mais antiga do Piauí. A primeira é Oeiras.', nm='PlacaParnagua', larg=560, alt=230)
placa_grande(11420, 'O nome', 'O nome Parnaguá vem do tupi: enseada de grande rio.', nm='PlacaNome', larg=440, alt=200)
placa_grande(12000, 'N. Sra. do Livramento', 'Padroeira de Parnaguá. A festa é no dia 8 de setembro.', nm='PlacaPadroeiraPA', larg=500, alt=210)
placa(12500, 'Praça Marquês de Paranaguá', nm='PlacaPraca')
placa_grande(13150, 'Capela do Mocambo', 'Memória da sesmaria e da história da cidade.', nm='PlacaMocambo', larg=480, alt=200)
placa_grande(13850, 'Lagoa de Parnaguá', 'Lagoa de Parnaguá — a maior lagoa do Piauí. Suas águas vêm do Rio Paraim.', nm='PlacaLagoa', larg=560, alt=230)
placa(21000, 'A pesca é tradição nesta lagoa.', nm='PlacaPesca')
placa_grande(20500, 'Lenda de Miridan', 'Diz a lenda que a lagoa nasceu das águas do Rio Paraim. É uma história antiga desta terra.', nm='PlacaMiridan', larg=520, alt=230)
node('DicaTutorial', 'Placas', 'Label', props={'offset_left': 380.0, 'offset_top': 330.0, 'offset_right': 1180.0, 'offset_bottom': 420.0,
     'theme_override_colors/font_color': 'Color(0.25, 0.13, 0.04, 1)', 'theme_override_colors/font_outline_color': 'Color(1, 0.96, 0.84, 1)',
     'theme_override_constants/outline_size': 8, 'theme_override_font_sizes/font_size': 30, 'text': '""', 'horizontal_alignment': 1, 'autowrap_mode': 3})

# ---------------- falas do Zeca (gatilhos) ----------------
node('FalasZeca', '.', 'Node2D')
VZ = S('res://scenes/VozGatilho.tscn')
for x, fala in [(3450, 'rf_festejo'), (6080, 'rf_riacho'), (11950, 'rf_igreja_livramento'), (13700, 'rf_lagoa')]:
    node('Voz_' + fala, 'FalasZeca', inst=VZ, props={'position': v(x, CHAO_Y), 'fala': q(fala)})

# ---------------- chegada ----------------
node('BandeirolasChegada', 'Decoracao', 'Node2D', props={'position': v(21400, CHAO_Y - 300), 'script': 'ExtResource("%s")' % SC('res://scripts/Bandeirolas.gd'), 'largura': '300', 'barriga': '40',
     'cores': 'PackedColorArray(0.9, 0.25, 0.2, 1, 0.98, 0.8, 0.2, 1, 0.2, 0.55, 0.3, 1, 0.2, 0.45, 0.85, 1)'})
node('Chegada', '.', inst=S('res://scenes/Chegada.tscn'), props={'position': v(21500, CHAO_Y)})

n = node('ZonaAgua', '.', 'Area2D', props={'position': v(11000, 960), 'collision_layer': 16, 'collision_mask': 2, 'script': 'ExtResource("%s")' % SC('res://scripts/ZonaAgua.gd')})
node('CollisionShape2D', 'ZonaAgua', 'CollisionShape2D', props={'shape': 'SubResource("%s")' % sub_rect(26000, 160)})

out = '[gd_scene load_steps=%d format=3]\n\n' % (len(ext) + len(subs) + 1)
for t, p, i in ext:
    out += '[ext_resource type="%s" path="%s" id="%s"]\n' % (t, p, i)
out += '\n' + '\n'.join(subs) + '\n' + '\n'.join(nodes)
open(P + 'scenes/Fase3_RiachoFrio.tscn', 'w').write(out)
print('ok', len(nodes), 'nós')
