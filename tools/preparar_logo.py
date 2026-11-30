#!/usr/bin/env python3
"""Prepara a logo da Editora Horizonte Social para a abertura do jogo.
Uso: python3 tools/preparar_logo.py <logo.jpg|png>
- tudo que é quase branco (fundo/borda de JPG) vira #FFFFFF puro;
- corta a margem branca e deixa uma folga uniforme;
- grava sprites/editora/logo_horizonte.png (no máx. 900 px no lado maior)
- descobre o azul-marinho da logo (cor escura mais frequente) e grava em sprites/editora/cor_texto.txt"""
import sys, os
import numpy as np
from PIL import Image
src = sys.argv[1]
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sprites", "editora")
os.makedirs(base, exist_ok=True)
im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(np.int16)
# quase branco (canais altos e pouca saturação) -> branco puro; suaviza a transição para não ficar serrilhado
mn = a.min(2); mx = a.max(2)
branco = (mn >= 236) & (mx - mn <= 18)
a[branco] = 255
claro = (~branco) & (mn >= 220) & (mx - mn <= 24)
a[claro] = np.clip(a[claro] + (255 - a[claro]) // 2, 0, 255)
out = Image.fromarray(a.astype(np.uint8))
# recorte da margem branca + folga de 4%
nb = np.argwhere(a.min(2) < 245)
if len(nb):
    y0, x0 = nb.min(0); y1, x1 = nb.max(0)
    pad = int(0.04 * max(y1 - y0, x1 - x0))
    y0 = max(0, y0 - pad); x0 = max(0, x0 - pad); y1 = min(a.shape[0] - 1, y1 + pad); x1 = min(a.shape[1] - 1, x1 + pad)
    out = out.crop((x0, y0, x1 + 1, y1 + 1))
w, h = out.size
s = min(1.0, 900.0 / max(w, h))
if s < 1.0:
    out = out.resize((int(w * s), int(h * s)), Image.LANCZOS)
# garante borda #FFFFFF depois do redimensionamento
b = np.asarray(out).astype(np.int16)
mn = b.min(2); mx = b.max(2)
b[(mn >= 240) & (mx - mn <= 14)] = 255
out = Image.fromarray(b.astype(np.uint8))
out.save(os.path.join(base, "logo_horizonte.png"))
# azul-marinho: pixels escuros e azulados; usa a mediana
p = b.reshape(-1, 3)
esc = p[(p.sum(1) < 300) & (p[:, 2] >= p[:, 0])]
cor = np.median(esc, 0).astype(int) if len(esc) > 50 else np.array([27, 42, 74])
open(os.path.join(base, "cor_texto.txt"), "w").write("#%02X%02X%02X\n" % tuple(cor))
print("logo:", out.size, "cor do texto: #%02X%02X%02X" % tuple(cor))
