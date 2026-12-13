import sys
from pathlib import Path

Path(snakemake.log[0]).parent.mkdir(parents=True, exist_ok=True)
sys.stdout = sys.stderr = open(snakemake.log[0], "w", buffering=1)

import pandas as pd
import yaml
import sys
from pathlib import Path

cfg = snakemake.config

counts = pd.read_csv(snakemake.input.counts, index_col=0)
metadata = pd.read_csv(snakemake.input.metadata, index_col=0)

print("Genes iniciales:", counts.shape[0])
print("Muestras en counts:", counts.shape[1])
print("Muestras en metadata:", metadata.shape[0])

# Alinear las muestras de ambas tablas
common = counts.columns.intersection(metadata.index)

if len(common) == 0:
    raise ValueError("No hay muestras comunes entre counts y metadata")

counts = counts.loc[:, common]
metadata = metadata.loc[common].copy()

# Seleccionar las condiciones de interes
condition = cfg["design"]["condition_column"]
test = cfg["design"]["test"]
reference = cfg["design"]["reference"]

metadata = metadata.loc[
    metadata[condition].isin([test, reference])
]

counts = counts.loc[:, metadata.index]

# Comprobar la integridad de los datos
assert counts.columns.equals(metadata.index)
assert not counts.isna().any().any()
assert (counts >= 0).all().all()
assert (counts % 1 == 0).all().all()
assert counts.index.is_unique
assert metadata.index.is_unique

counts = counts.astype(int)

print("\nDistribucion por condicion:")
print(metadata[condition].value_counts())

print("\nDistribucion por placa:")
print(pd.crosstab(metadata["plate"], metadata[condition]))

# Guardar los datos preparados
outdir = Path(snakemake.output.counts).parent
outdir.mkdir(parents=True, exist_ok=True)

counts.to_csv(snakemake.output.counts, sep="\t")
metadata.to_csv(snakemake.output.metadata, sep="\t")

print("\nPreparacion completada correctamente")
