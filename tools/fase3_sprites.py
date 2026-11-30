# Recorta os sprites da Fase 3 (fundo magenta #FF00FF, às vezes em degradê) com tolerância
# e limpa as franjas (sem halo branco nem magenta). Uso: python3 tools/fase3_sprites.py
# Ampliação (subsolo, gente animada, morcego...): python3 tools/fase3_sprites.py ampliacao
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
SRC = '/workspace/tdn/fase3_sprites/chatgpt/'
DST = 'sprites/riacho_frio/'

def chave_magenta(path):
    a = np.asarray(Image.open(SRC + path).convert('RGB')).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mag = np.minimum(R, B) - G            # "magentice"
    solto = (R > 150) & (B > 150) & (G < 120) & (np.abs(R - B) < 80) & (mag > 90)
    # fundo = magenta ligado à borda + qualquer magenta forte (buracos, ex.: janela do sino)
    lab, n = ndi.label(solto)
    borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fundo = np.isin(lab, list(borda)) | ((R > 195) & (B > 195) & (G < 80) & (np.abs(R - B) < 60))
    fundo = ndi.binary_opening(fundo, iterations=1) | ((R > 215) & (B > 215) & (G < 50))
    alpha = np.where(fundo, 0.0, 1.0)
    # anel de borda (até 3 px do fundo): alfa pela magentice e despill (tira o magenta da cor)
    dist = ndi.distance_transform_edt(~fundo)
    anel = (dist > 0) & (dist <= 3.5)
    m = np.clip(mag, 0, None)
    a_borda = 1.0 - np.clip((m - 25.0) / 170.0, 0, 1)
    alpha = np.where(anel, np.minimum(alpha, a_borda), alpha)
    # despill em tudo que tem magentice (mais forte perto da borda)
    peso = np.where(dist <= 6, 1.0, 0.6)
    exc = np.clip(mag - 6.0, 0, None) * peso
    R2 = np.clip(R - exc, 0, 255); B2 = np.clip(B - exc, 0, 255)
    rgb = np.stack([R2, G, B2], -1)
    # pixels claros e quase sem cor coladinhos no fundo (franja branca): somem
    lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    branco = anel & (lum > 215) & (sat < 40) & (dist <= 2)
    alpha = np.where(branco, 0.0, alpha)
    # suaviza 1 px a borda do alfa
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    alpha = np.minimum(np.asarray(al).astype(np.float32) / 255.0, np.where(fundo, 0, 1))
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    return out

def partes(rgba, min_gap=6, min_w=30):
    # separa por colunas vazias
    col = (rgba[..., 3] > 20).sum(0) > 0
    res = []; x = 0; W = rgba.shape[1]
    while x < W:
        if col[x]:
            x0 = x
            while x < W and col[x]: x += 1
            res.append([x0, x])
        else:
            x += 1
    # junta pedaços separados por vãos pequenos
    j = []
    for p in res:
        if j and p[0] - j[-1][1] < min_gap: j[-1][1] = p[1]
        else: j.append(p)
    out = []
    for x0, x1 in j:
        if x1 - x0 < min_w: continue
        sub = rgba[:, x0:x1]
        rows = np.where((sub[..., 3] > 20).sum(1) > 0)[0]
        out.append(sub[rows[0]:rows[-1] + 1])
    return out

def salvar(arr, nome, pad=4, largura=None):
    im = Image.fromarray(arr)
    im = Image.fromarray(np.pad(np.asarray(im), ((pad, pad), (pad, pad), (0, 0))))
    if largura and im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    im.save(DST + nome + '.png', optimize=True)
    print(nome, im.size)
    return im

# ---------- Ampliação da Fase 3 (pedidos em /workspace/tdn/fase3_sprites/pedidos_ampliacao.md) ----------
# Folhas do ChatGPT em fase3_sprites/chatgpt/amp_*.png -> sprites/riacho_frio/amp/<nome>.png
# (mesmos nomes dos provisórios de tools/fase3_placeholders.py; a cena não muda).
AMP_OBJ = {  # folha: [(nome, largura final), ...] da esquerda para a direita
    'amp_objetos_subsolo.png': [('poco_catavento', 460), ('raiz_degrau', 320), ('pedra_arenito', 140)],
    'amp_cenario.png': [('gado_pastando', 620), ('ilha_lagoa', 900), ('jenipapeiro', 420), ('viveiro_mudas', 520)],
    'amp_comidas.png': [('milho', 150), ('jenipapo', 150)],
}
AMP_QUADROS = {  # folha: (prefixo, nº de quadros, largura de cada quadro, alinhamento)
    'amp_morcego.png': ('morcego', 3, 220, 'centro'),
}
for _n in ['devoto_a', 'devoto_b', 'devoto_c', 'casal_forro', 'morador_a', 'morador_b', 'morador_c', 'pescador_a', 'pescador_b']:
    AMP_QUADROS['amp_%s.png' % _n] = (_n, 4, 230 if _n != 'casal_forro' else 300, 'pe')
AMP_LAJES = ('amp_lajes.png', ['laje_arenito', 'laje_folhelho', 'laje_aquifero', 'terra_corte'])

def _topo_terra(q):
    # primeira linha (com margem) em que não há mais céu azul nem grama verde em nenhuma coluna
    a = q.astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]
    ceu_grama = ((B > R + 20) & (B > 150)) | ((G > R + 10) & (G > B + 20))
    frac = ceu_grama.mean(1)
    ys = np.where(frac > 0.01)[0]
    ys = ys[ys < q.shape[0] // 3]
    return int(ys.max()) + 12 if len(ys) else 0

def _sem_emenda_x(a, ov=64):
    a = a.astype(np.float32)
    t = (np.arange(ov, dtype=np.float32) / (ov - 1))
    a[:, :ov] = a[:, :ov] * t[None, :, None] + a[:, -ov:] * (1 - t[None, :, None])
    return a[:, :-ov].clip(0, 255).astype(np.uint8)

def partes_n(rgba, n):
    # separa em n peças: corta em toda coluna vazia e junta os vãos menores até sobrar n
    col = (rgba[..., 3] > 20).sum(0) > 2
    runs = []; x = 0; W = rgba.shape[1]
    while x < W:
        if col[x]:
            x0 = x
            while x < W and col[x]: x += 1
            runs.append([x0, x])
        else:
            x += 1
    while len(runs) > n:
        g = min(range(len(runs) - 1), key=lambda k: runs[k + 1][0] - runs[k][1])
        runs[g][1] = runs[g + 1][1]; del runs[g + 1]
    out = []
    for x0, x1 in runs:
        sub = rgba[:, x0:x1]
        rows = np.where((sub[..., 3] > 20).sum(1) > 0)[0]
        out.append(sub[rows[0]:rows[-1] + 1])
    return out

def _ancora_pe(p):
    # meio da base (chão/sombra) nos 6% de baixo
    h = max(4, p.shape[0] * 6 // 100)
    xs = np.where((p[-h:, :, 3] > 100).any(0))[0]
    return int((xs.min() + xs.max()) // 2) if len(xs) else p.shape[1] // 2

def _sem_emenda(a, ov=48):
    # repete em x e y sem costura: mistura as bordas com o lado oposto
    a = a.astype(np.float32)
    t = (np.arange(ov, dtype=np.float32) / (ov - 1))
    a[:, :ov] = a[:, :ov] * t[None, :, None] + a[:, -ov:] * (1 - t[None, :, None])
    a = a[:, :-ov]
    a[:ov] = a[:ov] * t[:, None, None] + a[-ov:] * (1 - t[:, None, None])
    return a[:-ov].clip(0, 255).astype(np.uint8)

def ampliacao():
    import os
    global DST
    DST = 'sprites/riacho_frio/amp/'
    lista = DST + 'PROVISORIOS.txt'
    prov = set(open(lista).read().split()) if os.path.exists(lista) else set()
    feitos = []
    def tem(f):
        ok = os.path.exists(SRC + f)
        if not ok: print('(falta a folha)', f)
        return ok
    for f, nomes in AMP_OBJ.items():
        if not tem(f): continue
        ps = partes(chave_magenta(f), min_gap=10)  # amp_cenario: só 14 px entre a ilha e o jenipapeiro
        assert len(ps) == len(nomes), (f, len(ps))
        for (n, w), p in zip(nomes, ps):
            salvar(p, n, largura=w); feitos.append(n)
    for f, (pre, nq, w, alin) in AMP_QUADROS.items():
        if not tem(f): continue
        rgba = chave_magenta(f)
        if f == 'amp_pescador_a.png':
            # tarrafa: fios finos ficam rosados (mistura com o fundo) -> despill forte (a cena não tem rosa nem roxo)
            c = rgba[..., :3].astype(np.int16)
            exc = np.clip(np.minimum(c[..., 0], c[..., 2]) - c[..., 1] - 10, 0, None)
            c[..., 0] -= exc; c[..., 2] -= exc
            rosa = (c[..., 0] - c[..., 1] > 25) & (c[..., 2] - c[..., 1] > 5) & (rgba[..., 3] < 235)
            c[rosa] = (232, 222, 196)   # fio da tarrafa: creme
            rgba = np.dstack([c.clip(0, 255).astype(np.uint8), rgba[..., 3]])
        ps = partes_n(rgba, nq)
        assert len(ps) == nq, (f, len(ps))
        H = max(p.shape[0] for p in ps)
        if alin == 'pe':
            # pés no centro do quadro (o nó PessoaAnimada centra a textura): âncora = meio da base
            ancs = [_ancora_pe(p) for p in ps]
            meia = max(max(a, p.shape[1] - a) for a, p in zip(ancs, ps)) + 4
            W = 2 * meia
        else:
            W = max(p.shape[1] for p in ps) + 8
        for i, p in enumerate(ps):
            c = np.zeros((H + 8, W, 4), np.uint8)
            y0 = H + 4 - p.shape[0] if alin == 'pe' else 4 + (H - p.shape[0]) // 2
            x0 = meia - ancs[i] if alin == 'pe' else (W - p.shape[1]) // 2
            c[y0:y0 + p.shape[0], x0:x0 + p.shape[1]] = p
            im = Image.fromarray(c)
            if alin == 'pe':   # mesma escala em todos os quadros, pela altura (420 px)
                e = min(1.0, 420.0 / im.height)
            else:
                e = min(1.0, w / im.width)
            im = im.resize((round(im.width * e), round(im.height * e)), Image.LANCZOS)
            n = '%s_%d' % (pre, i); im.save(DST + n + '.png', optimize=True); print(n, im.size); feitos.append(n)
    f, nomes = AMP_LAJES
    if tem(f):
        ps = partes(chave_magenta(f), min_gap=20)
        assert len(ps) == len(nomes), (f, len(ps))
        for n, p in zip(nomes, ps):
            q = p[8:-8, 8:-8, :3]
            q = _sem_emenda(q)
            im = Image.fromarray(q).resize((256, 256), Image.LANCZOS).convert('RGBA')
            im.save(DST + n + '.png', optimize=True); print(n, im.size); feitos.append(n)
    if tem('amp_subsolo_fundo.png'):
        q = np.asarray(Image.open(SRC + 'amp_subsolo_fundo.png').convert('RGB'))
        q = q[_topo_terra(q):]  # tira a faixa de céu/grama do topo (fica estranho no subsolo)
        q = _sem_emenda_x(q, ov=80)  # a cena repete o fundo em x
        im = Image.fromarray(q).convert('RGBA').resize((2400, round(2400 * q.shape[0] / q.shape[1])), Image.LANCZOS)
        im.save(DST + 'subsolo_fundo.png', optimize=True); feitos.append('subsolo_fundo'); print('subsolo_fundo', im.size)
    prov -= set(feitos)
    open(lista, 'w').write('\n'.join(sorted(prov)) + '\n')
    print('ainda provisórios:', ' '.join(sorted(prov)) or 'nenhum')

if __name__ == '__main__':
    import sys
    if 'ampliacao' in sys.argv:
        ampliacao(); sys.exit(0)

if __name__ == '__main__':
    # Zeca no Faísca visto de trás/cima: 4 quadros de galope + 1 de pulo (mesma caixa para todos)
    ps = partes(chave_magenta('estrada_zeca_faisca.png'))
    assert len(ps) == 5, len(ps)
    W = max(p.shape[1] for p in ps); H = max(p.shape[0] for p in ps)
    for i, p in enumerate(ps):
        c = np.zeros((H, W, 4), np.uint8)
        y0 = H - p.shape[0]; x0 = (W - p.shape[1]) // 2
        c[y0:, x0:x0 + p.shape[1]] = p
        salvar(c, 'estrada_zeca_%d' % i, largura=300)
    nomes = ['estrada_pedra', 'estrada_lama', 'estrada_galho_solto', 'estrada_zebu', 'estrada_placa', 'estrada_bau']
    ps = partes(chave_magenta('estrada_obstaculos.png'))
    assert len(ps) == 6, len(ps)
    for n, p in zip(nomes, ps):
        if n != 'estrada_galho_solto':
            salvar(p, n, largura=420)
    ps = partes(chave_magenta('canoa.png'))
    salvar(ps[0], 'canoa', largura=900); salvar(ps[1], 'remo', largura=220)
    ps = partes(chave_magenta('piranha.png'))
    assert len(ps) == 3, len(ps)
    W = max(p.shape[1] for p in ps); H = max(p.shape[0] for p in ps)
    for i, p in enumerate(ps):
        c = np.zeros((H, W, 4), np.uint8)
        y0 = (H - p.shape[0]) // 2; c[y0:y0 + p.shape[0], :p.shape[1]] = p
        salvar(c, 'piranha_%d' % i, largura=360)
    salvar(partes(chave_magenta('peixe_lagoa.png'))[0], 'peixe_lagoa', largura=400)
    ps = partes(chave_magenta('igrejas.png'), min_gap=20)
    assert len(ps) == 3, len(ps)
    for n, p in zip(['igreja_azul', 'igreja_amarela', 'capela_mocambo'], ps):
        salvar(p, n, largura=900)

def chao_estrada():
    # Ladrilho vertical sem emenda: as últimas OV linhas se misturam com as primeiras (repete em y)
    a = np.asarray(Image.open(SRC + 'estrada_chao.png').convert('RGB')).astype(np.float32)
    H = a.shape[0]; OV = 300
    r = a[:H - OV].copy()
    t = (np.arange(OV, dtype=np.float32) / (OV - 1))[:, None, None]
    t = t * t * (3 - 2 * t)
    r[:OV] = a[H - OV:] * (1 - t) + a[:OV] * t
    Image.fromarray(r.astype(np.uint8)).save(DST + 'estrada_chao_tile.png', optimize=True)
    print('estrada_chao_tile', r.shape)
    return r

def galho_raiz(tile):
    # Tronco caído com raiz (traz o próprio pedaço de estrada): recorta a faixa do tronco,
    # puxa a cor da terra para a da estrada do jogo e esfuma em cima/embaixo para não parecer PNG solto.
    rgba = chave_magenta('galho_raiz.png').astype(np.float32)
    H, W = rgba.shape[:2]
    rgb = rgba[..., :3]; al = rgba[..., 3] / 255.0
    # faixa de estrada do ladrilho (centro) e do galho (centro também)
    def terra(img):
        R, G, B = img[..., 0], img[..., 1], img[..., 2]
        return (R > 150) & (R - G > 55) & (G - B > -10) & (R - B > 90)
    t_road = tile[:, 300:720][terra(tile[:, 300:720])]
    g_road_m = terra(rgb) & (al > 0.9)
    g_road = rgb[g_road_m]
    mu_t, sd_t = t_road.mean(0), t_road.std(0) + 1
    mu_g, sd_g = g_road.mean(0), g_road.std(0) + 1
    novo = (rgb - mu_g) / sd_g * sd_t + mu_t
    # mistura suave: só na terra (e um pouco nas bordas dela)
    w = ndi.gaussian_filter(g_road_m.astype(np.float32), 3)
    rgb = rgb * (1 - w[..., None]) + np.clip(novo, 0, 255) * w[..., None]
    # linha do tronco: linha com mais pixels "não terra" no meio da estrada
    cy = 478
    ys = np.arange(H, dtype=np.float32)[:, None]
    dy = np.abs(ys - cy)
    fade = np.clip(1 - (dy - 170) / 110, 0, 1)
    fade = fade * fade * (3 - 2 * fade)
    a2 = al * np.broadcast_to(fade, al.shape)
    y0, y1 = int(cy - 285), int(cy + 285)
    out = np.dstack([rgb, a2 * 255])[y0:y1].clip(0, 255).astype(np.uint8)
    # largura da estrada dentro do galho (para escalar igual à estrada do jogo)
    cols = g_road_m[cy - 250:cy - 150].mean(0) > 0.5
    xs = np.where(cols)[0]
    print('galho: estrada x', xs.min(), xs.max())
    Image.fromarray(out).save(DST + 'estrada_galho_raiz.png', optimize=True)
    print('estrada_galho_raiz', out.shape)

if __name__ == '__main__':
    tile = chao_estrada()
    R, G, B = tile[..., 0], tile[..., 1], tile[..., 2]
    terra = (R > 150) & (R - G > 55) & (R - B > 90)
    cols = np.where(terra.mean(0) > 0.6)[0]
    print('ladrilho: estrada x', cols.min(), cols.max())
    galho_raiz(tile)
    # fundo da lagoa (sem recorte; é cenário de fundo)
    Image.open(SRC + 'lagoa_fundo.png').convert('RGB').save(DST + 'lagoa_fundo.png', optimize=True)
