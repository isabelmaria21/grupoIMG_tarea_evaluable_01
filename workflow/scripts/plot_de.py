import sys
from pathlib import Path

Path(snakemake.log[0]).parent.mkdir(parents=True, exist_ok=True)
sys.stdout = sys.stderr = open(snakemake.log[0], "w", buffering=1)

import argparse
import pandas as pd
import numpy as np
import yaml
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path


from types import SimpleNamespace
args = SimpleNamespace(
    results=snakemake.input.results,
    outdir=str(Path(snakemake.output.volcano).parent)
)


cfg = snakemake.config

alpha = cfg["deseq2"]["alpha"]
lfc = cfg["deseq2"]["lfc_threshold"]

outdir = Path(args.outdir)
outdir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(args.results, sep="\t")

# Clasificar los genes
df["status"] = "No DE"

df.loc[
    (df["padj"] < alpha) &
    (df["log2FoldChange"] > lfc),
    "status"
] = "UP"

df.loc[
    (df["padj"] < alpha) &
    (df["log2FoldChange"] < -lfc),
    "status"
] = "DOWN"

colors = {
    "No DE": "#BDBDBD",
    "UP": "#B2182B",
    "DOWN": "#2166AC"
}

# VOLCANO PLOT
volcano = df.dropna(
    subset=["padj", "log2FoldChange"]
).copy()

volcano["minus_log10_padj"] = -np.log10(
    volcano["padj"].clip(lower=1e-300)
)

fig, ax = plt.subplots(figsize=(9, 7))

for status in ["No DE", "DOWN", "UP"]:
    subset = volcano[volcano["status"] == status]

    ax.scatter(
        subset["log2FoldChange"],
        subset["minus_log10_padj"],
        s=9,
        alpha=0.65,
        color=colors[status],
        label=f"{status} (n={len(subset)})",
        linewidths=0
    )

ax.axvline(-lfc, color="black", linestyle="--")
ax.axvline(lfc, color="black", linestyle="--")
ax.axhline(-np.log10(alpha), color="black", linestyle="--")

ax.set_xlabel("log2 Fold Change")
ax.set_ylabel("-log10 adjusted p-value")
ax.set_title("Volcano plot: tumor vs normal")
ax.legend(frameon=False)

fig.tight_layout()
fig.savefig(outdir / "plot_volcano.png", dpi=300)
plt.close(fig)

# MA PLOT
ma = df.dropna(
    subset=["baseMean", "log2FoldChange"]
).copy()

ma = ma.loc[ma["baseMean"] > 0]

fig, ax = plt.subplots(figsize=(9, 7))

for status in ["No DE", "DOWN", "UP"]:
    subset = ma[ma["status"] == status]

    ax.scatter(
        subset["baseMean"],
        subset["log2FoldChange"],
        s=9,
        alpha=0.65,
        color=colors[status],
        label=f"{status} (n={len(subset)})",
        linewidths=0
    )

ax.set_xscale("log")
ax.axhline(0, color="black", linewidth=1)
ax.axhline(lfc, color="black", linestyle="--")
ax.axhline(-lfc, color="black", linestyle="--")

ax.set_xlabel("Mean normalized counts")
ax.set_ylabel("log2 Fold Change")
ax.set_title("MA plot: tumor vs normal")
ax.legend(frameon=False)

fig.tight_layout()
fig.savefig(outdir / "plot_ma.png", dpi=300)
plt.close(fig)

print("Volcano plot generado correctamente")
print("MA plot generado correctamente")
