"""Dibuja el grafico del codo con los SSE guardados en datos/salida."""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
DESTINO = BASE / "figuras" / "fig31_codo_kmeans.jpg"

valores_k = range(2, 7)
sse = []
for k in valores_k:
    texto = (BASE / "datos" / "salida" / f"c1_kmeans_iris_k{k}.txt").read_text(encoding="utf-8")
    sse.append(float(re.search(r"squared errors: ([\d.]+)", texto).group(1)))

fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
ax.plot(valores_k, sse, color="#257de0", linewidth=2, marker="o", markersize=8, zorder=3)
for k, valor in zip(valores_k, sse):
    ax.annotate(f"{valor:.2f}", (k, valor), xytext=(8, 8), textcoords="offset points", color="#333333")
ax.set_title("SSE de SimpleKMeans según el número de clústeres (Iris)", loc="left", fontsize=12)
ax.set_xlabel("Número de clústeres (k)")
ax.set_ylabel("Within cluster SSE")
ax.set_xticks(list(valores_k))
ax.set_xlim(1.8, 6.4)
ax.set_ylim(0, 14)
ax.grid(axis="y", color="#e4e4e0", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(DESTINO)
print(f"Grafico guardado en figuras/{DESTINO.name}")
