import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path
from textwrap import fill

data = pd.read_csv(snakemake.input[0], sep="\t")

alpha = snakemake.config["deseq2"]["alpha"]

data = data[
    data["Adjusted P-value"] < alpha
].sort_values("Adjusted P-value").head(10)

fig, ax = plt.subplots(figsize=(12, 7))

subset = snakemake.wildcards.subset
direction = snakemake.wildcards.direction
library = snakemake.wildcards.library

if data.empty:

    ax.text(
        0.5, 0.5,
        "No significant enriched terms",
        ha="center",
        va="center",
        transform=ax.transAxes
    )

    ax.set_axis_off()

else:

    scores = -np.log10(
        data["Adjusted P-value"].clip(
            lower=np.finfo(float).tiny
        )
    )

    labels = [fill(term, 55) for term in data["Term"]]

    color = "firebrick" if direction == "up" else "steelblue"

    ax.barh(labels, scores, color=color)

    ax.invert_yaxis()

    ax.set_xlabel("-log10 adjusted p-value")
    ax.grid(axis="x", alpha=0.3)

ax.set_title(
    f"Functional enrichment: {subset} | {direction.upper()} | {library}"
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
    log.write(f"Subset: {subset}\n")
    log.write(f"Direction: {direction}\n")
    log.write(f"Library: {library}\n")
    log.write(f"Terms plotted: {len(data)}\n")
    log.write("Figura generada correctamente\n")
