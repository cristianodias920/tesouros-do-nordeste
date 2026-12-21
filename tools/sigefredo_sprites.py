# Recorta e importa os sprites da Fase 1 — Sigefredo Pacheco (PI).
# Lê os 14 PNGs do ChatGPT em /workspace/tdn/sigefredo_sprites/chatgpt/
# e salva em /workspace/tdn/project/sprites/sigefredo/ com nomes fixos.
# Uso: python3 tools/sigefredo_sprites.py
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as ndi

SRC = '/workspace/tdn/sigefredo_sprites/chatgpt/'
DST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sprites', 'sigefredo')
os.makedirs(DST, exist_ok=True)


def chave_magenta(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mag = np.minimum(R, B) - G
    solto = (R > 150) & (B > 150) & (G < 120) & (np.abs(R - B) < 80) & (mag > 90)
    lab, _ = ndi.label(solto)
    borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fundo = np.isin(lab, list(borda)) | ((R > 195) & (B > 195) & (G < 80) & (np.abs(R - B) < 60))
    fundo = ndi.binary_opening(fundo, iterations=1) | ((R > 215) & (B > 215) & (G < 50))
    alpha = np.where(fundo, 0.0, 1.0)
    dist = ndi.distance_transform_edt(~fundo)
    anel = (dist > 0) & (dist <= 3.5)
    m = np.clip(mag, 0, None)
    a_borda = 1.0 - np.clip((m - 22.0) / 160.0, 0, 1)
    alpha = np.where(anel, np.minimum(alpha, a_borda), alpha)
    # despill forte nas bordas e suave no interior para eliminar halo magenta
    peso = np.where(dist <= 6, 1.0, 0.55)
    exc = np.clip(mag - 5.0, 0, None) * peso
    R2 = np.clip(R - exc, 0, 255)
    B2 = np.clip(B - exc, 0, 255)
    rgb = np.stack([R2, G, B2], -1)
    lum = rgb.mean(-1)
    sat = rgb.max(-1) - rgb.min(-1)
    branco = anel & (lum > 215) & (sat < 40) & (dist <= 2)
    alpha = np.where(branco, 0.0, alpha)
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    alpha = np.minimum(np.asarray(al).astype(np.float32) / 255.0, np.where(fundo, 0, 1))
    return np.dstack([rgb, alpha * 255]).astype(np.uint8)


def partes(rgba, min_gap=6, min_w=30):
    col = (rgba[..., 3] > 20).sum(0) > 0
    res = []
    x = 0
    W = rgba.shape[1]
    while x < W:
        if col[x]:
            x0 = x
            while x < W and col[x]:
                x += 1
            res.append([x0, x])
        else:
            x += 1
    j = []
    for p in res:
        if j and p[0] - j[-1][1] < min_gap:
            j[-1][1] = p[1]
        else:
            j.append(p)
    out = []
    for x0, x1 in j:
        if x1 - x0 < min_w:
            continue
        sub = rgba[:, x0:x1]
        rows = np.where((sub[..., 3] > 20).sum(1) > 0)[0]
        if len(rows):
            out.append(sub[rows[0]:rows[-1] + 1])
    return out


def aparar_base_suave(rgba, frac_base=0.0):
    """Apara uma fração da base (se > 0) com leve transição alpha para assentar natural no piso."""
    if frac_base <= 0.0:
        return rgba
    h = rgba.shape[0]
    corte = max(0, int(h * (1.0 - frac_base)))
    arr = rgba[:corte].copy()
    # suaviza os últimos 6 px da base para não ficar linha dura
    fade = min(6, arr.shape[0])
    for i in range(fade):
        f = (fade - i) / float(fade + 1)
        arr[arr.shape[0] - 1 - i, :, 3] = (arr[arr.shape[0] - 1 - i, :, 3].astype(np.float32) * (0.35 + 0.65 * f)).astype(np.uint8)
    # remove colunas totalmente vazias nas laterais após o corte
    cols = np.where((arr[..., 3] > 20).sum(0) > 0)[0]
    if len(cols):
        arr = arr[:, cols[0]:cols[-1] + 1]
    return arr


def salvar(arr, nome, pad=4, largura=None, altura=None):
    im = Image.fromarray(arr)
    if pad > 0:
        im = Image.fromarray(np.pad(np.asarray(im), ((pad, pad), (pad, pad), (0, 0))))
    if altura and im.height > altura:
        im = im.resize((round(im.width * altura / im.height), altura), Image.LANCZOS)
    elif largura and im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    p = os.path.join(DST, nome + '.png')
    im.save(p, optimize=True)
    print(f"  {nome:28s} -> {im.size}")
    return im


def salvar_fundo(src_name, dst_name, largura=2400, altura=800):
    im = Image.open(os.path.join(SRC, src_name)).convert('RGB')
    im = im.resize((largura, altura), Image.LANCZOS)
    p = os.path.join(DST, dst_name + '.png')
    im.save(p, optimize=True)
    print(f"  {dst_name:28s} -> {im.size} [BG]")
    return im


def salvar_animacao(src_name, prefixo, n_esperado, largura_quadro=230):
    rgba = chave_magenta(os.path.join(SRC, src_name))
    ps = partes(rgba)
    assert len(ps) == n_esperado, f"{src_name}: esperado {n_esperado} quadros, achou {len(ps)}"
    # alinha todos os quadros na mesma altura (pés no fundo, centralizado horizontalmente)
    max_w = max(p.shape[1] for p in ps)
    max_h = max(p.shape[0] for p in ps)
    imgs = []
    for i, p in enumerate(ps):
        if prefixo == 'sig_cabra' and i == 1:
            # remove o chao desconectado embaixo da cabra no quadro no ar
            lab, n = ndi.label(p[..., 3] > 30)
            if n > 1:
                counts = [(int((lab == c).sum()), c) for c in range(1, n + 1)]
                counts.sort(reverse=True)
                keep = lab == counts[0][1]
                # dilata 2px para preservar antialias da borda do corpo
                keep = ndi.binary_dilation(keep, iterations=2)
                p = p.copy()
                p[~keep] = 0
                rows = np.where((p[..., 3] > 20).sum(1) > 0)[0]
                cols = np.where((p[..., 3] > 20).sum(0) > 0)[0]
                p = p[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
        canvas = np.zeros((max_h, max_w, 4), dtype=np.uint8)
        h, w = p.shape[:2]
        x0 = (max_w - w) // 2
        y0 = (max_h - h) // 2 if (prefixo == 'sig_cabra' and i == 1) else (max_h - h)
        canvas[y0:y0 + h, x0:x0 + w] = p
        imgs.append(salvar(canvas, f"{prefixo}_{i}", pad=4, largura=largura_quadro))
    return imgs


def make_contact_sheet(items, out_path, cols=4, cell_w=460, cell_h=340):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell_w, rows * cell_h), (46, 74, 58))
    draw = ImageDraw.Draw(sheet)
    # padrão xadrez sutil para ver transparência e eventuais halos
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            x0, y0 = c * cell_w, r * cell_h
            for yy in range(y0, y0 + cell_h - 28, 24):
                for xx in range(x0, x0 + cell_w, 24):
                    if ((xx // 24) + (yy // 24)) % 2 == 0:
                        draw.rectangle([xx, yy, min(xx + 23, x0 + cell_w - 1), min(yy + 23, y0 + cell_h - 29)], fill=(58, 90, 72))
            draw.rectangle([x0, y0 + cell_h - 28, x0 + cell_w - 1, y0 + cell_h - 1], fill=(24, 34, 28))
            draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + cell_h - 1], outline=(100, 140, 115), width=2)
            if idx >= len(items):
                continue
            name, im = items[idx]
            im_rgba = im.convert('RGBA')
            avail_w, avail_h = cell_w - 20, cell_h - 42
            scale = min(avail_w / im_rgba.width, avail_h / im_rgba.height, 1.0)
            nw, nh = max(1, int(im_rgba.width * scale)), max(1, int(im_rgba.height * scale))
            thumb = im_rgba.resize((nw, nh), Image.LANCZOS)
            px = x0 + (cell_w - nw) // 2
            py = y0 + (cell_h - 28 - nh) // 2
            sheet.paste(thumb, (px, py), thumb)
            draw.text((x0 + 8, y0 + cell_h - 22), f"{name} ({im.width}x{im.height})", fill=(235, 245, 220))
    sheet.save(out_path, optimize=True)
    print(f"Contact sheet: {out_path} ({sheet.size})")


def main():
    print("Importando sprites de Sigefredo Pacheco...")
    sheet1 = []
    sheet2 = []

    # Fundos (sem magenta)
    sheet1.append(('sig_fundo_cidade', salvar_fundo('sig_fundo_cidade.png', 'sig_fundo_cidade', 2400, 800)))
    sheet1.append(('sig_fundo_serra', salvar_fundo('sig_fundo_serra.png', 'sig_fundo_serra', 2400, 800)))
    sheet1.append(('sig_cachoeira_pedra_negra', salvar_fundo('sig_cachoeira_pedra_negra.png', 'sig_cachoeira_pedra_negra', 2400, 960)))

    # Peças únicas
    p_ig = partes(chave_magenta(os.path.join(SRC, 'sig_igreja_matriz.png')))
    assert len(p_ig) == 1
    sheet1.append(('sig_igreja_matriz', salvar(p_ig[0], 'sig_igreja_matriz', altura=760)))

    p_cras = partes(chave_magenta(os.path.join(SRC, 'sig_cras.png')))
    assert len(p_cras) == 1
    sheet1.append(('sig_cras', salvar(p_cras[0], 'sig_cras', altura=560)))

    p_abr = partes(chave_magenta(os.path.join(SRC, 'sig_abrigo_pinturas.png')))
    assert len(p_abr) == 1
    sheet1.append(('sig_abrigo_pinturas', salvar(p_abr[0], 'sig_abrigo_pinturas', largura=1200)))

    # Multi-peças
    multi = [
        ('sig_escada_poco.png', [('sig_escada_poco', 460), ('sig_laje_molhada', 360), ('sig_pedras_riacho', 300)]),
        ('sig_mirante_serra.png', [('sig_mirante_serra', 600), ('sig_degraus_serra', 460)]),
        ('sig_mudas_caju.png', [('sig_canteiro_mudas', 420), ('sig_cajueiro_jovem', 380)]),
        ('sig_tesouros.png', [('sig_caju', 150), ('sig_melancia', 150), ('sig_pedrinha_pintada', 150), ('sig_gotinha', 150)]),
    ]
    for fn, specs in multi:
        ps = partes(chave_magenta(os.path.join(SRC, fn)))
        assert len(ps) == len(specs), f"{fn}: esperado {len(specs)}, achou {len(ps)}"
        for arr, (nome, larg) in zip(ps, specs):
            sheet1.append((nome, salvar(arr, nome, largura=larg)))

    # Animados (pessoas do CRAS + cabra)
    for fn, pref, n, larg in [
        ('sig_assistente_social.png', 'sig_assistente_social', 4, 230),
        ('sig_crianca_oficina.png', 'sig_crianca_oficina', 4, 230),
        ('sig_idosa_banco.png', 'sig_idosa_banco', 4, 240),
        ('sig_cabra.png', 'sig_cabra', 3, 220),
    ]:
        imgs = salvar_animacao(fn, pref, n, larg)
        for i, im in enumerate(imgs):
            sheet2.append((f"{pref}_{i}", im))

    os.makedirs('/workspace/tdn/sigefredo_sprites/preview', exist_ok=True)
    make_contact_sheet(sheet1, '/workspace/tdn/sigefredo_sprites/preview/contact_sheet_1.png', cols=4, cell_w=460, cell_h=340)
    make_contact_sheet(sheet2, '/workspace/tdn/sigefredo_sprites/preview/contact_sheet_2.png', cols=4, cell_w=340, cell_h=340)
    print("Concluído!")


if __name__ == '__main__':
    main()
