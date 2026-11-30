# Sprites PROVISÓRIOS da ampliação da Fase 3 (Riacho Frio com subsolo + Parnaguá maior).
# Pinta em "aquarela" simples (PIL) com os MESMOS nomes de arquivo que os sprites finais do ChatGPT vão ter.
# Não sobrescreve um arquivo que já exista (o final do ChatGPT ganha); use --force para repintar tudo.
# Os finais entram com: python3 tools/fase3_sprites.py ampliacao   (ver fase3_sprites/pedidos_ampliacao.md)
# Uso: python3 tools/fase3_placeholders.py [--force]
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
DST = 'sprites/riacho_frio/amp/'
FORCE = '--force' in sys.argv
os.makedirs(DST, exist_ok=True)
rnd = random.Random(7)

def salvar(im, nome):
    p = DST + nome + '.png'
    if os.path.exists(p) and not FORCE and not _provisorio(nome):
        print('mantido (final):', nome); return
    im.save(p, optimize=True)
    _marcar(nome)
    print('provisório:', nome, im.size)

LISTA = DST + 'PROVISORIOS.txt'
def _lista():
    return set(open(LISTA).read().split()) if os.path.exists(LISTA) else set()
def _provisorio(nome):
    return nome in _lista()
def _marcar(nome):
    s = _lista(); s.add(nome)
    open(LISTA, 'w').write('\n'.join(sorted(s)) + '\n')

def aquarela(im, blur=1.2, grao=10):
    a = np.asarray(im).astype(np.float32)
    n = np.random.default_rng(3).normal(0, grao, a.shape[:2])[..., None]
    a[..., :3] = np.clip(a[..., :3] + n, 0, 255)
    out = Image.fromarray(a.astype(np.uint8), 'RGBA')
    rgb = out.convert('RGB').filter(ImageFilter.GaussianBlur(blur * 0.5))
    al = out.getchannel('A').filter(ImageFilter.GaussianBlur(0.7))
    rgb.putalpha(al)
    return rgb

def contorno(im, cor=(70, 40, 20), larg=3):
    al = im.getchannel('A')
    borda = al.filter(ImageFilter.MaxFilter(larg * 2 + 1))
    base = Image.new('RGBA', im.size, cor + (0,))
    base.putalpha(borda)
    base.alpha_composite(im)
    return base

def tile(cor1, cor2, nome, listras=0, pontos=0, sz=256, seed=1):
    r = np.random.default_rng(seed)
    y = np.arange(sz)[:, None] * np.ones((1, sz))
    x = np.ones((sz, 1)) * np.arange(sz)[None, :]
    t = 0.5 + 0.25 * np.sin(2 * math.pi * (y / sz) * max(1, listras) + np.sin(2 * math.pi * x / sz) * 0.8) + r.normal(0, 0.08, (sz, sz))
    t = np.clip(t, 0, 1)[..., None]
    c = np.array(cor1)[None, None] * (1 - t) + np.array(cor2)[None, None] * t
    im = Image.fromarray(c.astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    for i in range(pontos):
        px, py = r.integers(0, sz, 2); rr = r.integers(2, 6)
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(170, 215, 240, 200))
    return im.filter(ImageFilter.GaussianBlur(1.0))

def pessoa(roupa, pele, cabelo, quadro, gesto='acena', chapeu=None, saia=False, item=None, w=230, h=340):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w // 2; pe = h - 8
    passo = [0, 10, 0, -10][quadro] if gesto == 'anda' else 0
    # pernas
    d.line([cx - 14, pe - 110, cx - 18 + passo, pe], fill=(60, 50, 45), width=18)
    d.line([cx + 14, pe - 110, cx + 18 - passo, pe], fill=(60, 50, 45), width=18)
    # corpo
    if saia:
        d.polygon([(cx - 40, pe - 190), (cx + 40, pe - 190), (cx + 62, pe - 70), (cx - 62, pe - 70)], fill=roupa)
    else:
        d.rounded_rectangle([cx - 40, pe - 205, cx + 40, pe - 100], 18, fill=roupa)
    # braços
    # ângulo do braço a partir do corpo (0 = caído, 180 = erguido)
    ang = {'acena': [140, 110, 140, 165][quadro], 'anda': [20, -10, 20, 35][quadro], 'conversa': [60, 80, 60, 45][quadro],
           'danca': [150, 70, 150, 70][quadro], 'rede': [70, 55, 70, 85][quadro]}[gesto]
    for lado, a in ((1, ang), (-1, 20 if gesto != 'danca' else 220 - ang)):
        ar = math.radians(a)
        x0, y0 = cx + lado * 38, pe - 195
        x1, y1 = x0 + lado * 70 * math.sin(ar), y0 + 70 * math.cos(ar)
        d.line([x0, y0, x1, y1], fill=pele, width=16)
        if lado == 1 and item == 'bandeira':
            d.line([x1, y1, x1, y1 - 110], fill=(110, 70, 30), width=6)
            d.polygon([(x1, y1 - 110), (x1 + 60, y1 - 95), (x1, y1 - 75)], fill=(240, 240, 250))
        if lado == 1 and item == 'rede':
            d.line([x1, y1, x1 + 40, y1 + 60], fill=(200, 190, 160), width=4)
            for k in range(5):
                d.line([x1 + k * 8, y1 + 10, x1 + k * 8 + 30, y1 + 90], fill=(200, 190, 160), width=2)
    # cabeça
    d.ellipse([cx - 32, pe - 275, cx + 32, pe - 205], fill=pele)
    d.chord([cx - 34, pe - 282, cx + 34, pe - 225], 180, 360, fill=cabelo)
    if chapeu:
        d.ellipse([cx - 58, pe - 268, cx + 58, pe - 248], fill=chapeu)
        d.rounded_rectangle([cx - 30, pe - 300, cx + 30, pe - 256], 12, fill=chapeu)
    return contorno(aquarela(im))

def main():
    # ---- subsolo ----
    W, H = 2400, 1200
    a = np.zeros((H, W, 3), np.float32)
    faixas = [(0, 230, (196, 140, 80), (220, 170, 100)), (230, 520, (214, 168, 98), (232, 196, 128)),
              (520, 760, (92, 84, 88), (118, 108, 110)), (760, 1200, (198, 160, 104), (176, 150, 110))]
    rr = np.random.default_rng(5)
    for y0, y1, c1, c2 in faixas:
        yy = np.arange(y0, y1)[:, None]; xx = np.arange(W)[None, :]
        t = 0.5 + 0.3 * np.sin(yy / 23.0 + np.sin(xx / 180.0) * 2) + rr.normal(0, 0.06, (y1 - y0, W))
        t = np.clip(t, 0, 1)[..., None]
        a[y0:y1] = np.array(c1) * (1 - t) + np.array(c2) * t
    im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    for i in range(700):   # água nos poros do arenito e no aquífero
        y = rr.integers(250, 500) if i < 300 else rr.integers(800, 1180)
        x = rr.integers(0, W); r = rr.integers(2, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 205, 235, 255))
    for i in range(40):    # raízes descendo do topo
        x = rr.integers(0, W); y = 0; pts = [(x, y)]
        for k in range(8):
            x += rr.integers(-25, 25); y += rr.integers(15, 35); pts.append((x, y))
        d.line(pts, fill=(110, 75, 40, 255), width=int(rr.integers(3, 8)))
    for k in range(6):     # bolsões de água do aquífero
        x = rr.integers(100, W - 300); y = rr.integers(880, 1100)
        d.ellipse([x, y, x + rr.integers(180, 380), y + rr.integers(50, 110)], fill=(120, 185, 225, 255))
    im = im.filter(ImageFilter.GaussianBlur(1.6))
    # vinheta escura nas bordas de cima (é dentro da terra)
    v = np.asarray(im).astype(np.float32); yy = np.linspace(0, 1, H)[:, None, None]
    v[..., :3] *= (0.72 + 0.28 * np.clip(yy * 3, 0, 1)); im = Image.fromarray(v.astype(np.uint8), 'RGBA')
    salvar(im, 'subsolo_fundo')
    salvar(tile((205, 150, 85), (232, 190, 120), 'laje_arenito', 3, 30, seed=2), 'laje_arenito')
    salvar(tile((70, 66, 72), (104, 98, 102), 'laje_folhelho', 9, 0, seed=3), 'laje_folhelho')
    salvar(tile((176, 140, 96), (150, 170, 175), 'laje_aquifero', 2, 60, seed=4), 'laje_aquifero')
    salvar(tile((150, 100, 58), (182, 128, 76), 'terra_corte', 4, 0, seed=6), 'terra_corte')
    ag = Image.new('RGBA', (512, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(ag)
    d.rectangle([0, 12, 512, 90], fill=(110, 175, 220, 230))
    for x in range(0, 512, 32): d.arc([x, 4, x + 32, 22], 0, 180, fill=(230, 245, 255, 255), width=3)
    salvar(aquarela(ag, grao=6), 'agua_subsolo')
    # poço com cata-vento (base enterrada: a terra faz parte do sprite)
    im = Image.new('RGBA', (460, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([20, 690, 440, 760], fill=(140, 100, 60))
    for x0, x1 in ((150, 160), (300, 310)): d.line([x0, 720, 225, 150], fill=(120, 120, 130), width=10); d.line([x1, 720, 235, 150], fill=(120, 120, 130), width=10)
    for k in range(4): d.line([170 + k * 10, 600 - k * 120, 290 - k * 10, 600 - k * 120], fill=(120, 120, 130), width=6)
    for k in range(16):
        an = k * math.pi / 8; d.line([230, 140, 230 + 110 * math.cos(an), 140 + 110 * math.sin(an)], fill=(200, 200, 210), width=14)
    d.ellipse([214, 124, 246, 156], fill=(90, 90, 100)); d.polygon([(240, 140), (360, 110), (360, 170)], fill=(190, 60, 50))
    d.rectangle([60, 600, 160, 720], fill=(150, 150, 155)); d.ellipse([60, 585, 160, 615], fill=(70, 90, 110))
    d.rounded_rectangle([300, 560, 420, 700], 8, fill=(200, 200, 205)); d.line([360, 700, 360, 720], fill=(120, 120, 130), width=8)
    salvar(contorno(aquarela(im)), 'poco_catavento')
    im = Image.new('RGBA', (320, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 14, 316, 46], 16, fill=(122, 82, 44)); 
    for x in range(20, 300, 60): d.line([x, 40, x - 10, 68], fill=(110, 72, 40), width=6)
    d.line([10, 22, 310, 26], fill=(160, 112, 66), width=5)
    salvar(contorno(aquarela(im), larg=2), 'raiz_degrau')
    im = Image.new('RGBA', (140, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(20, 90), (40, 30), (90, 14), (126, 50), (110, 104), (50, 110)], fill=(226, 170, 96))
    for k in range(8): x, y = 40 + k * 9, 40 + (k * 13) % 50; d.ellipse([x, y, x + 8, y + 8], fill=(170, 220, 245))
    d.line([(60, 26), (100, 40)], fill=(255, 245, 210), width=4)
    salvar(contorno(aquarela(im), larg=2), 'pedra_arenito')
    for i in range(3):
        im = Image.new('RGBA', (220, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        up = [-40, 0, 35][i]
        for s in (1, -1):
            d.polygon([(110, 64), (110 + s * 100, 64 + up), (110 + s * 80, 80 + up // 2), (110 + s * 55, 70 + up // 3), (110 + s * 30, 84)], fill=(70, 55, 70))
        d.ellipse([88, 50, 132, 96], fill=(95, 75, 85)); d.polygon([(96, 54), (102, 36), (108, 54)], fill=(95, 75, 85)); d.polygon([(112, 54), (118, 36), (124, 54)], fill=(95, 75, 85))
        d.ellipse([98, 62, 106, 70], fill=(255, 240, 200)); d.ellipse([114, 62, 122, 70], fill=(255, 240, 200))
        salvar(contorno(aquarela(im), (40, 30, 40), 2), 'morcego_%d' % i)
    # ---- gente animada (4 quadros cada) ----
    gente = {
        'devoto_a': dict(roupa=(240, 240, 245), pele=(120, 78, 50), cabelo=(40, 30, 25), gesto='anda', saia=True, item='bandeira'),
        'devoto_b': dict(roupa=(70, 110, 170), pele=(96, 62, 40), cabelo=(200, 200, 200), gesto='anda', chapeu=(200, 170, 100)),
        'devoto_c': dict(roupa=(230, 120, 140), pele=(140, 92, 60), cabelo=(40, 25, 20), gesto='anda', saia=True),
        'casal_forro': dict(roupa=(220, 70, 60), pele=(130, 86, 56), cabelo=(40, 28, 20), gesto='danca', saia=True),
        'morador_a': dict(roupa=(160, 90, 150), pele=(150, 100, 70), cabelo=(220, 220, 220), gesto='acena', saia=True),
        'morador_b': dict(roupa=(240, 200, 80), pele=(110, 72, 48), cabelo=(30, 20, 15), gesto='conversa'),
        'morador_c': dict(roupa=(90, 160, 110), pele=(170, 120, 85), cabelo=(60, 40, 25), gesto='conversa', chapeu=(170, 130, 70)),
        'pescador_a': dict(roupa=(80, 140, 190), pele=(120, 80, 52), cabelo=(30, 22, 18), gesto='rede', saia=True, item='rede'),
        'pescador_b': dict(roupa=(200, 180, 140), pele=(100, 66, 44), cabelo=(30, 22, 18), gesto='acena', chapeu=(210, 180, 110)),
    }
    for nome, kw in gente.items():
        for q in range(4):
            salvar(pessoa(quadro=q, **kw), '%s_%d' % (nome, q))
    # ---- cenário ----
    im = Image.new('RGBA', (620, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 225, 620, 260], fill=(120, 150, 70))
    for x0, cor in ((40, (240, 235, 225)), (300, (200, 150, 100))):
        d.rounded_rectangle([x0, 110, x0 + 200, 200], 40, fill=cor); d.ellipse([x0 + 170, 120, x0 + 240, 175], fill=cor)
        for lx in (x0 + 20, x0 + 60, x0 + 140, x0 + 180): d.line([lx, 190, lx, 240], fill=cor, width=14)
        d.polygon([(x0 + 60, 112), (x0 + 90, 80), (x0 + 110, 112)], fill=cor)
    d.rounded_rectangle([500, 100, 600, 170], 30, fill=(120, 80, 50)); d.line([510, 160, 510, 240], fill=(120, 80, 50), width=12); d.line([590, 160, 590, 240], fill=(120, 80, 50), width=12)
    salvar(contorno(aquarela(im)), 'gado_pastando')
    im = Image.new('RGBA', (900, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 200, 900, 340], fill=(110, 170, 210, 180)); d.ellipse([60, 170, 840, 300], fill=(150, 120, 70)); d.ellipse([90, 150, 810, 250], fill=(120, 170, 70))
    d.line([600, 200, 610, 40], fill=(110, 75, 40), width=18); d.ellipse([520, 0, 720, 110], fill=(70, 140, 60))
    salvar(contorno(aquarela(im)), 'ilha_lagoa')
    im = Image.new('RGBA', (420, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([110, 590, 310, 620], fill=(120, 90, 50)); d.polygon([(190, 600), (230, 600), (220, 250), (200, 250)], fill=(120, 85, 50))
    for cx, cy, r in ((210, 200, 150), (120, 260, 100), (300, 250, 110), (210, 110, 110)): d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=(80, 140, 60))
    for k in range(9): x, y = 110 + (k * 37) % 200, 180 + (k * 53) % 120; d.ellipse([x, y, x + 26, y + 30], fill=(150, 120, 70))
    salvar(contorno(aquarela(im)), 'jenipapeiro')
    im = Image.new('RGBA', (520, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([20, 150, 500, 175], fill=(150, 105, 60)); d.line([40, 175, 40, 255], fill=(130, 90, 50), width=12); d.line([480, 175, 480, 255], fill=(130, 90, 50), width=12)
    for k in range(9):
        x = 40 + k * 52; d.rectangle([x, 115, x + 34, 150], fill=(40, 40, 40)); d.line([x + 17, 115, x + 17, 70], fill=(70, 130, 50), width=5); d.ellipse([x + 4, 55, x + 30, 85], fill=(90, 170, 70))
    d.ellipse([0, 235, 520, 260], fill=(120, 90, 50))
    salvar(contorno(aquarela(im)), 'viveiro_mudas')
    im = Image.new('RGBA', (150, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(30, 220), (75, 5), (120, 220)], fill=(110, 170, 70)); d.ellipse([45, 40, 105, 200], fill=(245, 210, 80))
    for y in range(55, 190, 14): d.line([50, y, 100, y], fill=(220, 180, 60), width=3)
    d.polygon([(30, 220), (60, 90), (75, 220)], fill=(130, 190, 80))
    salvar(contorno(aquarela(im), larg=2), 'milho')
    im = Image.new('RGBA', (150, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([15, 35, 135, 165], fill=(150, 115, 70)); d.ellipse([40, 60, 80, 95], fill=(185, 150, 105)); d.line([75, 38, 80, 6], fill=(90, 60, 30), width=6)
    salvar(contorno(aquarela(im), larg=2), 'jenipapo')

if __name__ == '__main__':
    main()
