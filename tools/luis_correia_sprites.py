#!/usr/bin/env python3
# Recorta e importa os sprites da Fase 2 — Luís Correia (PI).
# Lê os PNGs do ChatGPT em /workspace/tdn/luis_correia/chatgpt/ (fundo quase branco)
# e salva em /workspace/tdn/project/sprites/luis_correia/ com nomes fixos.
# Uso: python3 tools/luis_correia_sprites.py
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as ndi

SRC = '/workspace/tdn/luis_correia/chatgpt/'
DST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sprites', 'luis_correia')
PREV = '/workspace/tdn/luis_correia/preview'
os.makedirs(DST, exist_ok=True)
os.makedirs(PREV, exist_ok=True)

TOL = 12          # tolerância a partir de #FFFFFF (cada canal >= 255-TOL)
TOL_SUAVE = 30    # faixa de transição na borda (antialias claro)


def chave_branco(path, tol=TOL):
    """Remove só o branco ligado às bordas (flood-fill), preservando brancos internos
    (paredes da igreja, garça, espuma, velas claras)."""
    rgb = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    mn = rgb.min(-1)
    cand = mn >= 255 - tol
    lab, n = ndi.label(cand)
    borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fundo = np.isin(lab, list(borda))
    # transição suave: pixels claros vizinhos do fundo ganham alpha parcial
    dist = ndi.distance_transform_edt(~fundo)
    anel = (dist > 0) & (dist <= 2.0)
    claro = np.clip((mn - (255 - TOL_SUAVE)) / float(TOL_SUAVE - tol), 0, 1)
    alpha = np.ones_like(mn)
    alpha[fundo] = 0.0
    alpha[anel] = np.minimum(alpha[anel], 1.0 - 0.85 * claro[anel])
    # descontamina a borda: tira o branco misturado nos pixels semitransparentes
    a3 = alpha[..., None]
    safe = np.maximum(a3, 0.15)
    rgb2 = np.clip((rgb - 255.0 * (1.0 - a3)) / safe, 0, 255)
    rgb2 = np.where(a3 < 1.0, rgb2, rgb)
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5))
    alpha = np.minimum(np.asarray(al).astype(np.float32) / 255.0, np.where(fundo, 0.0, 1.0))
    return np.dstack([rgb2, alpha * 255]).astype(np.uint8)


def componentes(rgba, min_area=400, dilata=6):
    """Agrupa pedaços próximos (dilatação) e devolve recortes, cada um com seus componentes."""
    mask = rgba[..., 3] > 24
    lab, n = ndi.label(mask)
    keep = np.zeros_like(mask)
    for c in range(1, n + 1):
        if (lab == c).sum() >= min_area:
            keep |= lab == c
    grp = ndi.binary_dilation(keep, iterations=dilata)
    gl, gn = ndi.label(grp)
    comps = []
    for c in range(1, gn + 1):
        m = (gl == c) & keep
        ys, xs = np.where(m)
        if len(ys) == 0:
            continue
        comps.append({'mask': m, 'box': (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1),
                      'cx': xs.mean(), 'cy': ys.mean(), 'area': len(ys)})
    return comps


def recorte(rgba, comps):
    m = np.zeros(rgba.shape[:2], bool)
    for c in comps:
        m |= c['mask']
    m = ndi.binary_dilation(m, iterations=2)  # mantém o antialias da borda
    out = rgba.copy()
    out[~m] = 0
    ys, xs = np.where(out[..., 3] > 8)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def linhas(comps, n_linhas):
    """Separa componentes em faixas horizontais (linhas) pelos maiores vãos verticais."""
    cs = sorted(comps, key=lambda c: c['cy'])
    if n_linhas <= 1:
        return [cs]
    centros = [c['cy'] for c in cs]
    gaps = sorted(range(len(centros) - 1), key=lambda i: centros[i + 1] - centros[i], reverse=True)[:n_linhas - 1]
    cortes = sorted(gaps)
    grupos, ini = [], 0
    for g in cortes:
        grupos.append(cs[ini:g + 1])
        ini = g + 1
    grupos.append(cs[ini:])
    return grupos


def salvar(arr, nome, largura=None, altura=None, pad=4):
    im = Image.fromarray(arr)
    if pad:
        im = Image.fromarray(np.pad(np.asarray(im), ((pad, pad), (pad, pad), (0, 0))))
    if altura and im.height > altura:
        im = im.resize((round(im.width * altura / im.height), altura), Image.LANCZOS)
    elif largura and im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    im.save(os.path.join(DST, nome + '.png'), optimize=True)
    print(f"  {nome:26s} -> {im.size}")
    return im


def prancha(fn, nomes_por_linha, **kw):
    """nomes_por_linha: lista de listas de nomes, da linha de cima para baixo; em cada linha, da esquerda para a direita."""
    rgba = chave_branco(os.path.join(SRC, fn))
    comps = componentes(rgba, **kw)
    grupos = linhas(comps, len(nomes_por_linha))
    saida = []
    for gi, (g, nomes) in enumerate(zip(grupos, nomes_por_linha)):
        g = sorted(g, key=lambda c: c['cx'])
        if len(g) != len(nomes):
            # junta componentes extras ao vizinho mais próximo em x (ex.: respingos)
            print(f"  aviso: {fn} linha {gi+1}: {len(g)} componentes para {len(nomes)} peças; agrupando por proximidade")
            while len(g) > len(nomes):
                # funde o menor com o vizinho mais próximo
                k = min(range(len(g)), key=lambda i: g[i]['area'])
                viz = [j for j in (k - 1, k + 1) if 0 <= j < len(g)]
                j = min(viz, key=lambda j: abs(g[j]['cx'] - g[k]['cx']))
                a, b = sorted((k, j))
                g[a] = {'mask': g[a]['mask'] | g[b]['mask'], 'cx': (g[a]['cx'] + g[b]['cx']) / 2,
                        'cy': g[a]['cy'], 'area': g[a]['area'] + g[b]['area']}
                del g[b]
        assert len(g) == len(nomes), f"{fn} linha {gi+1}: {len(g)} x {len(nomes)}"
        for c, nome in zip(g, nomes):
            saida.append((nome, c))
    return rgba, saida


def fundo(src, dst, largura):
    im = Image.open(os.path.join(SRC, src)).convert('RGB')
    h = round(im.height * largura / im.width)
    im = im.resize((largura, h), Image.LANCZOS)
    im.save(os.path.join(DST, dst + '.png'), optimize=True)
    print(f"  {dst:26s} -> {im.size} [fundo]")
    # versão suave: leve desfoque + clareada, para camadas distantes
    s = im.filter(ImageFilter.GaussianBlur(2.2))
    a = np.asarray(s).astype(np.float32)
    a = a * 0.82 + 255.0 * 0.18
    s = Image.fromarray(a.astype(np.uint8))
    s.save(os.path.join(DST, dst + '_suave.png'), optimize=True)
    print(f"  {dst + '_suave':26s} -> {s.size} [fundo suave]")
    return im


def contato(items, out, cols=5, cw=380, chh=300):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * chh), (40, 90, 120))
    d = ImageDraw.Draw(sheet)
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * cw, r * chh
            for yy in range(y0, y0 + chh - 26, 20):
                for xx in range(x0, x0 + cw, 20):
                    if ((xx // 20) + (yy // 20)) % 2 == 0:
                        d.rectangle([xx, yy, min(xx + 19, x0 + cw - 1), min(yy + 19, y0 + chh - 27)], fill=(52, 108, 140))
            i = r * cols + c
            if i >= len(items):
                continue
            nome, im = items[i]
            im = im.convert('RGBA')
            sc = min((cw - 16) / im.width, (chh - 40) / im.height, 1.0)
            t = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            sheet.paste(t, (x0 + (cw - t.width) // 2, y0 + (chh - 26 - t.height) // 2), t)
            d.text((x0 + 6, y0 + chh - 20), f"{nome} ({im.width}x{im.height})", fill=(255, 255, 230))
    sheet.save(out)
    print('contato:', out, sheet.size)


def chao_areia():
    """Tile de chão de areia clara no MESMO formato de scenery_v2/chao_tile.png (2160x970,
    exibido a 0.5 => 1080x485; a superfície fica na linha ~84 da textura, igual ao chão de terra,
    para os pés do Zeca ficarem alinhados). Aquarela procedural de areia clara, repetível sem emenda
    (ruído periódico), na mesma paleta da areia de lc_fundo_praia.png, com marquinhas de vento,
    grãozinhos e algumas conchinhas/pedrinhas pequenas."""
    from scipy.ndimage import gaussian_filter
    ref = np.asarray(Image.open(os.path.join(os.path.dirname(DST), 'scenery_v2', 'chao_tile.png')).convert('RGBA'))
    th, tw = ref.shape[:2]
    bg = np.asarray(Image.open(os.path.join(SRC, 'lc_fundo_praia.png')).convert('RGB')).astype(np.float32)
    W = bg.shape[1]; H = bg.shape[0]
    amostra = bg[int(H * 0.845):int(H * 0.925), int(W * 0.30):int(W * 0.60)]
    base = np.median(amostra.reshape(-1, 3), axis=0)
    base = base * 0.55 + np.array([250, 230, 190], np.float32) * 0.45   # clareia um pouco
    rng = np.random.default_rng(11)

    def ruido(escala_y, escala_x):
        n = rng.standard_normal((th, tw)).astype(np.float32)
        # filtro gaussiano com mode wrap => periódico (tile sem emenda)
        n = gaussian_filter(n, (escala_y, escala_x), mode='wrap')
        return n / (n.std() + 1e-6)

    manchas = ruido(26, 70)          # manchas largas de aquarela
    grao = ruido(1.2, 1.2)           # grão fino
    yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
    vento = np.sin(2 * np.pi * (yy / 150.0) + 1.6 * np.sin(2 * np.pi * xx / (tw / 3.0)) + 0.7 * np.sin(2 * np.pi * xx / (tw / 7.0)))
    vento *= np.clip((yy - 130) / 220.0, 0, 1)

    lum = manchas * 5.0 + grao * 1.6 + vento * 3.2
    prof = np.clip((yy - 84) / float(th - 84), 0, 1)[..., None]
    topo = base + np.array([2, 3, 6], np.float32)
    baixo = base * np.array([0.93, 0.90, 0.84], np.float32)
    out = np.zeros((th, tw, 4), np.float32)
    out[..., :3] = topo * (1 - prof) + baixo * prof + lum[..., None] * np.array([1.0, 0.95, 0.8])
    # faixa clara logo abaixo da superfície
    faixa = np.clip(1.0 - np.abs(yy - 100) / 24.0, 0, 1)[..., None]
    out[..., :3] = out[..., :3] * (1 - 0.18 * faixa) + np.array([254, 240, 208]) * 0.18 * faixa

    im = Image.fromarray(np.clip(np.dstack([out[..., :3], np.full((th, tw), 255)]), 0, 255).astype(np.uint8), 'RGBA')
    # conchinhas e pedrinhas pequenas, espalhadas (com cópias nas bordas para repetir sem corte)
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    cores = [(252, 244, 228), (236, 206, 170), (214, 170, 140), (246, 226, 196)]
    for k in range(46):
        cx = int(rng.integers(0, tw)); cy = int(rng.integers(150, th - 20))
        r = int(rng.integers(5, 11)); cor = cores[int(rng.integers(0, len(cores)))]
        for ox in (-tw, 0, tw):
            for oy in (-th, 0, th):
                x, y = cx + ox, cy + oy
                if rng.random() < 0.5:
                    d.pieslice([x - r, y - r, x + r, y + r], 180, 360, fill=cor, outline=(170, 130, 90))
                    for s in (-0.5, 0, 0.5):
                        d.line([x, y, x + s * r, y - r * 0.8], fill=(190, 150, 105), width=1)
                else:
                    d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=cor, outline=(176, 140, 100))
    a = np.asarray(im).astype(np.float32).copy()
    # perfil de alpha da superfície igual ao do chão de terra (linha ~80), suavizado
    alpha = ref[..., 3].astype(np.float32)
    linha = np.array([np.argmax(alpha[:, x] > 200) for x in range(tw)], np.float32)
    from scipy.ndimage import uniform_filter1d
    linha_s = uniform_filter1d(linha, 60, mode='wrap')
    alvo = 80 + (linha_s - linha_s.mean()) * 0.35 + 2.0 * np.sin(2 * np.pi * np.arange(tw) / (tw / 12.0))
    novo_alpha = np.zeros_like(alpha)
    for x in range(tw):
        t0 = alvo[x]
        novo_alpha[:, x] = np.clip((np.arange(th) - (t0 - 8)) / 16.0, 0, 1) * 255
    a[..., 3] = novo_alpha
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    im.save(os.path.join(DST, 'lc_chao_areia.png'), optimize=True)
    print(f"  {'lc_chao_areia':26s} -> {im.size}")
    return im


def chao_areia_alto():
    """Versão alta (tile + cópias), como sig_chao_terra_alto."""
    im = Image.open(os.path.join(DST, 'lc_chao_areia.png')).convert('RGBA')
    W, H = im.size
    alto = Image.new('RGBA', (W, H * 4))
    for k in range(4):
        alto.paste(im, (0, k * H))
    alto.save(os.path.join(DST, 'lc_chao_areia_alto.png'), optimize=True)
    print(f"  {'lc_chao_areia_alto':26s} -> {alto.size}")
    return alto


def main():
    itens = []
    print('Fundos...')
    itens.append(('lc_fundo_praia', fundo('lc_fundo_praia.png', 'lc_fundo_praia', 2400)))
    itens.append(('lc_fundo_dunas_lagoa', fundo('lc_fundo_dunas_lagoa.png', 'lc_fundo_dunas_lagoa', 2400)))
    itens.append(('lc_porto_encontro', fundo('lc_porto_encontro.png', 'lc_porto_encontro', 2400)))

    print('Peças únicas...')
    for fn, nome, alt in [('lc_igreja_matriz.png', 'lc_igreja_matriz', 760),
                          ('lc_cras.png', 'lc_cras', 560),
                          ('lc_arvore_penteada.png', 'lc_arvore_penteada', 620)]:
        rgba = chave_branco(os.path.join(SRC, fn))
        comps = componentes(rgba)
        itens.append((nome, salvar(recorte(rgba, comps), nome, altura=alt)))

    print('Pranchas...')
    planos = [
        ('lc_cidade_praia.png', [['lc_casa_praia', 'lc_quiosque'], ['lc_coqueiro', 'lc_coqueiros3']],
         {'lc_casa_praia': 620, 'lc_quiosque': 560, 'lc_coqueiro': 520, 'lc_coqueiros3': 560}),
        ('lc_dunas_pecas.png', [['lc_duna_grande'], ['lc_duna_pequena', 'lc_restinga']],
         {'lc_duna_grande': 1500, 'lc_duna_pequena': 800, 'lc_restinga': 520}),
        ('lc_kitesurf.png', [['lc_pipa_vermelha', 'lc_pipa_azul'], ['lc_kitesurfista', 'lc_prancha']],
         {'lc_pipa_vermelha': 420, 'lc_pipa_azul': 420, 'lc_kitesurfista': 520, 'lc_prancha': 420}),
        ('lc_corais_mare.png', [['lc_corais'], ['lc_pedra_coral', 'lc_passarela']],
         {'lc_corais': 1400, 'lc_pedra_coral': 460, 'lc_passarela': 760}),
        ('lc_manguezal.png', [['lc_mangue', 'lc_mangue_menor', 'lc_garca']],
         {'lc_mangue': 760, 'lc_mangue_menor': 520, 'lc_garca': 420}),
        ('lc_molhe_pecas.png', [['lc_molhe'], ['lc_barco_pesca', 'lc_calcadao']],
         {'lc_molhe': 1500, 'lc_barco_pesca': 560, 'lc_calcadao': 760}),
        ('lc_tesouros_bichos.png', [['lc_coco', 'lc_concha', 'lc_estrela', 'lc_mini_pipa'],
                                    ['lc_caranguejo', 'lc_tartaruguinha', 'lc_filhote_tartaruga', 'lc_peixe_boi']],
         {}),
    ]
    for fn, nomes, tams in planos:
        rgba, saida = prancha(fn, nomes)
        for nome, c in saida:
            arr = recorte(rgba, [c])
            larg = tams.get(nome, 170 if nome in ('lc_coco', 'lc_concha', 'lc_estrela', 'lc_mini_pipa', 'lc_tartaruguinha') else 300)
            itens.append((nome, salvar(arr, nome, largura=larg)))

    print('Pessoas animadas (3 linhas x 2 quadros)...')
    rgba, saida = prancha('lc_pessoas_anim.png', [['lc_pescador_0', 'lc_pescador_1'],
                                                  ['lc_crianca_bola_0', 'lc_crianca_bola_1'],
                                                  ['lc_instrutora_kite_0', 'lc_instrutora_kite_1']])
    grupos = {}
    for nome, c in saida:
        grupos.setdefault(nome.rsplit('_', 1)[0], []).append((nome, recorte(rgba, [c])))
    for pref, lst in grupos.items():
        lst.sort()
        mh = max(a.shape[0] for _, a in lst)
        mw = max(a.shape[1] for _, a in lst)
        for nome, a in lst:
            canvas = np.zeros((mh, mw, 4), np.uint8)
            y0 = mh - a.shape[0]
            x0 = (mw - a.shape[1]) // 2
            canvas[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
            itens.append((nome, salvar(canvas, nome, altura=420)))

    print('Chão de areia...')
    itens.append(('lc_chao_areia', chao_areia()))
    chao_areia_alto()
    contato(itens, os.path.join(PREV, 'contato_sprites.png'))
    print('Concluído!')


if __name__ == '__main__':
    main()
