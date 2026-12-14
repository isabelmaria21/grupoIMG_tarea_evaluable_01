import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

parser = argparse.ArgumentParser()

parser.add_argument("--counts", required=True)
parser.add_argument("--metadata", required=True)
parser.add_argument("--config", required=True)
parser.add_argument("--n", type=int, required=True)
parser.add_argument("--seed", type=int, required=True)
parser.add_argument("--output-counts", required=True)
parser.add_argument("--output-metadata", required=True)

args = parser.parse_args()

with open(args.config) as f:
    cfg = yaml.safe_load(f)

counts = pd.read_csv(
    args.counts, sep="\t", index_col=0
)

metadata = pd.read_csv(
    args.metadata, sep="\t", index_col=0
)

condition = cfg["design"]["condition_column"]

groups = [
    cfg["design"]["test"],
    cfg["design"]["reference"]
]

if args.n <= 0:
    raise ValueError("El tamano muestral debe ser positivo")

if not metadata.index.is_unique or not counts.columns.is_unique:
    raise ValueError("Existen identificadores de muestras duplicados")

rng = np.random.default_rng(args.seed)

selected = []

# Seleccionar el mismo numero de muestras por condicion.
for group in groups:
    samples = metadata.index[metadata[condition] == group]

    if len(samples) < args.n:
        raise ValueError(
            f"No hay suficientes muestras en {group}"
        )

    selected.extend(
        rng.choice(samples, size=args.n, replace=False)
    )

# Generar los subconjuntos de datos.
subset_metadata = metadata.loc[selected]
subset_counts = counts.loc[:, selected]

Path(args.output_counts).parent.mkdir(
    parents=True, exist_ok=True
)

Path(args.output_metadata).parent.mkdir(
    parents=True, exist_ok=True
)

subset_counts.to_csv(args.output_counts, sep="\t")
subset_metadata.to_csv(args.output_metadata, sep="\t")

print("Tamano por grupo:", args.n)
print("Semilla:", args.seed)
print("Numero total de muestras:", len(subset_metadata))

print("\nMuestras por condicion:")
print(subset_metadata[condition].value_counts())

print("\nDistribucion por placa:")
print(pd.crosstab(
    subset_metadata["plate"],
    subset_metadata[condition]
))

print("Submuestreo completado correctamente")
