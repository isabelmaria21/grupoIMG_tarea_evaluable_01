import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

data = pd.read_csv(snakemake.input[0], sep="\t")

metrics = {
    "n_de": "Number of DE genes",
    "sensitivity": "Sensitivity",
    "fdp": "False discovery proportion",
    "jaccard": "Jaccard index",
    "spearman_lfc": "Spearman correlation"
}

fig, axes = plt.subplots(2, 3, figsize=(15, 9))

axes = axes.flatten()

for ax, (metric, title) in zip(axes, metrics.items()):

    summary = data.groupby("n")[metric].agg(
        ["mean", "std"]
    )

    ax.errorbar(
        summary.index,
        summary["mean"],
        yerr=summary["std"],
        marker="o",
        capsize=5,
        linewidth=2
    )

    ax.set_title(title)
    ax.set_xlabel("Samples per condition (n)")
    ax.set_ylabel(title)
    ax.set_xticks(summary.index)
    ax.grid(alpha=0.3)

    if metric == "fdp":
        ax.axhline(0.05, linestyle="--", color="red")

axes[-1].axis("off")

fig.suptitle(
    "Stability of differential expression analysis",
    fontsize=16
)

fig.tight_layout()

Path(snakemake.output[0]).parent.mkdir(
    parents=True, exist_ok=True
)

fig.savefig(
    snakemake.output[0],
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

Path(snakemake.log[0]).parent.mkdir(
    parents=True, exist_ok=True
)

with open(snakemake.log[0], "w") as log:
    log.write("Figura de metricas generada correctamente\n")
