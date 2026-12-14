import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

rows = []

for path in snakemake.input:

    path = Path(path)
    subset = path.parent.name

    n, seed = subset.split("_")
    n = int(n[1:])
    seed = int(seed[1:])

    data = pd.read_csv(path, sep="\t")

    rows.append({
        "n": n,
        "seed": seed,
        "runtime_seconds": float(data["s"].iloc[0])
    })

runtime = pd.DataFrame(rows).sort_values(["n", "seed"])

Path(snakemake.output.table).parent.mkdir(
    parents=True, exist_ok=True
)

runtime.to_csv(
    snakemake.output.table,
    sep="\t",
    index=False
)

summary = runtime.groupby("n")["runtime_seconds"].agg(
    ["mean", "std"]
)

fig, ax = plt.subplots(figsize=(8, 6))

ax.errorbar(
    summary.index,
    summary["mean"],
    yerr=summary["std"],
    marker="o",
    capsize=5,
    linewidth=2
)

ax.set_xlabel("Samples per condition (n)")
ax.set_ylabel("Execution time (seconds)")
ax.set_title("DESeq2 computational performance")
ax.set_xticks(summary.index)
ax.grid(alpha=0.3)

fig.tight_layout()

fig.savefig(
    snakemake.output.plot,
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

Path(snakemake.log[0]).parent.mkdir(
    parents=True, exist_ok=True
)

with open(snakemake.log[0], "w") as log:
    log.write(summary.to_string() + "\n")
    log.write("Figura de rendimiento generada correctamente\n")
