import argparse
from pathlib import Path

import pandas as pd
import gseapy as gp
import yaml


parser = argparse.ArgumentParser()

parser.add_argument("--genes", required=True)
parser.add_argument("--library", required=True)
parser.add_argument("--config", required=True)
parser.add_argument("--output", required=True)

args = parser.parse_args()

# Cargar la configuracion del proyecto.
with open(args.config) as f:
    config = yaml.safe_load(f)

library = config["enrichment"]["libraries"][args.library]

# Leer los genes diferencialmente expresados.
data = pd.read_csv(args.genes, sep="\t")

genes = (
    data["gene"]
    .dropna()
    .astype(str)
    .str.strip()
    .unique()
    .tolist()
)

genes = [gene for gene in genes if gene]

if not genes:
    print("Lista de genes vacia. Se omite el enriquecimiento.")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    columns = [
        "Gene_set",
        "Term",
        "Overlap",
        "P-value",
        "Adjusted P-value",
        "Old P-value",
        "Old Adjusted P-value",
        "Odds Ratio",
        "Combined Score",
        "Genes"
    ]

    pd.DataFrame(columns=columns).to_csv(
        output, sep="\t", index=False
    )

    print("Archivo vacio generado:", output)
    raise SystemExit(0)

print("Biblioteca:", library)
print("Numero de genes:", len(genes))

# Ejecutar el enriquecimiento funcional con Enrichr.
enrichment = gp.enrichr(
    gene_list=genes,
    gene_sets=library,
    organism="human",
    outdir=None,
    cutoff=0.05,
    no_plot=True
)

# Ordenar los resultados por significacion estadistica.
results = enrichment.results.sort_values(
    "Adjusted P-value"
)

# Guardar los resultados.
output = Path(args.output)
output.parent.mkdir(parents=True, exist_ok=True)

results.to_csv(output, sep="\t", index=False)

significant = results[
    results["Adjusted P-value"] < 0.05
]

print("Terminos totales:", len(results))
print("Terminos significativos:", len(significant))
print("Archivo generado:", output)
print("Enriquecimiento completado correctamente")
