import pandas as pd
import numpy as np
from scipy.stats import spearmanr
from pathlib import Path

alpha = snakemake.config["deseq2"]["alpha"]
lfc_threshold = snakemake.config["deseq2"]["lfc_threshold"]

def get_de(data):
    return set(data.loc[
        (data["padj"] < alpha) &
        (data["log2FoldChange"].abs() > lfc_threshold),
        "gene"
    ])

full = pd.read_csv(snakemake.input.full, sep="\t")
F = get_de(full)

rows = []

for path in snakemake.input.subsets:

    path = Path(path)
    subset = path.parent.name

    n, seed = subset.split("_")
    n = int(n[1:])
    seed = int(seed[1:])

    data = pd.read_csv(path, sep="\t")
    S = get_de(data)

    intersection = len(S & F)
    union = len(S | F)

    sensitivity = intersection / len(F) if F else np.nan
    fdp = len(S - F) / len(S) if S else np.nan
    jaccard = intersection / union if union else np.nan

    merged = full[["gene", "log2FoldChange"]].merge(
        data[["gene", "log2FoldChange"]],
        on="gene",
        suffixes=("_full", "_subset")
    ).dropna()

    rho = spearmanr(
        merged["log2FoldChange_full"],
        merged["log2FoldChange_subset"]
    ).statistic if len(merged) > 1 else np.nan

    rows.append({
        "n": n,
        "seed": seed,
        "n_de": len(S),
        "sensitivity": sensitivity,
        "fdp": fdp,
        "jaccard": jaccard,
        "spearman_lfc": rho
    })

metrics = pd.DataFrame(rows).sort_values(["n", "seed"])

Path(snakemake.output.metrics).parent.mkdir(
    parents=True, exist_ok=True
)

metrics.to_csv(
    snakemake.output.metrics,
    sep="\t",
    index=False,
    na_rep="NA"
)

metrics[["n", "seed", "n_de"]].to_csv(
    snakemake.output.n_de,
    sep="\t",
    index=False
)
Path(snakemake.log[0]).parent.mkdir(parents=True, exist_ok=True)

with open(snakemake.log[0], "w") as log:
    log.write(f"Genes DE de referencia: {len(F)}\n")
    log.write(f"Subconjuntos analizados: {len(metrics)}\n")
    log.write("Metricas calculadas correctamente\n")
    log.write(metrics.to_string(index=False) + "\n")
