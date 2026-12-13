import sys
from pathlib import Path

Path(snakemake.log[0]).parent.mkdir(parents=True, exist_ok=True)
sys.stdout = sys.stderr = open(snakemake.log[0], "w", buffering=1)

import argparse
import pandas as pd
import numpy as np
import yaml
from pathlib import Path
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats


from types import SimpleNamespace
args = SimpleNamespace(
    counts=snakemake.input.counts,
    metadata=snakemake.input.metadata,
    outdir=str(Path(snakemake.output.summary).parent),
    threads=snakemake.threads
)


cfg = snakemake.config

outdir = Path(args.outdir)
outdir.mkdir(parents=True, exist_ok=True)

counts = pd.read_csv(args.counts, sep="\t", index_col=0)
metadata = pd.read_csv(args.metadata, sep="\t", index_col=0)

# PyDESeq2 requiere muestras en filas y genes en columnas
counts = counts.loc[:, metadata.index].T.astype(int)

condition = cfg["design"]["condition_column"]
test = cfg["design"]["test"]
reference = cfg["design"]["reference"]
alpha = cfg["deseq2"]["alpha"]
lfc_threshold = cfg["deseq2"]["lfc_threshold"]

metadata[condition] = pd.Categorical(
    metadata[condition],
    categories=[reference, test]
)

covariates = cfg["design"]["covariates"]
strategy = cfg["design"]["plate_strategy"]

# Comprobar si el modelo con covariables es estimable
active_covariates = [
    c for c in covariates if metadata[c].nunique() > 1
]

model_columns = active_covariates + [condition]

matrix = pd.get_dummies(
    metadata[model_columns],
    drop_first=True,
    dtype=float
)

matrix = np.column_stack(
    [np.ones(len(metadata)), matrix.to_numpy()]
)

estimable = (
    np.linalg.matrix_rank(matrix) == matrix.shape[1]
    and matrix.shape[0] > matrix.shape[1]
)

if not estimable:
    if strategy == "drop_if_not_estimable":
        active_covariates = []
        print("Covariables retiradas: modelo no estimable")
    else:
        raise ValueError("Modelo estadistico no estimable")

design = "~ " + " + ".join(
    active_covariates + [condition]
)

print("Modelo utilizado:", design)
print("Numero de muestras:", counts.shape[0])
print("Numero de genes:", counts.shape[1])

dds = DeseqDataSet(
    counts=counts,
    metadata=metadata,
    design=design,
    refit_cooks=True,
    n_cpus=args.threads
)

dds.deseq2()

stats = DeseqStats(
    dds,
    contrast=[condition, test, reference],
    alpha=alpha,
    n_cpus=args.threads
)

stats.summary()

results = stats.results_df.copy()
results.index.name = "gene"

results = results.sort_values("padj")

significant = results.loc[
    results["padj"] < alpha
].copy()

de = significant.loc[
    significant["log2FoldChange"].abs() > lfc_threshold
].copy()

up = de.loc[
    de["log2FoldChange"] > lfc_threshold
]

down = de.loc[
    de["log2FoldChange"] < -lfc_threshold
]

results.to_csv(
    outdir / "deseq2_all_results.tsv", sep="\t"
)

significant.to_csv(
    outdir / "deseq2_significant.tsv", sep="\t"
)

de.to_csv(
    outdir / "deseq2_de.tsv", sep="\t"
)

up.to_csv(
    outdir / "genes_up.tsv", sep="\t"
)

down.to_csv(
    outdir / "genes_down.tsv", sep="\t"
)

summary = {
    "n_samples": len(metadata),
    "n_genes": len(results),
    "n_significant": len(significant),
    "n_de": len(de),
    "n_up": len(up),
    "n_down": len(down),
    "design": design
}

pd.DataFrame([summary]).to_csv(
    outdir / "de_summary.tsv",
    sep="\t",
    index=False
)

print("\n=== RESUMEN DEL ANALISIS ===")

for key, value in summary.items():
    print(f"{key}: {value}")

print("Analisis diferencial completado correctamente")
