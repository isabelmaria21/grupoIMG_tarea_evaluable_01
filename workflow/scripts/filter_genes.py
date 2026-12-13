import argparse
import pandas as pd
import yaml
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--counts", required=True)
parser.add_argument("--metadata", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--summary", required=True)
args = parser.parse_args()

with open("config/config.yaml") as f:
    cfg = yaml.safe_load(f)

counts = pd.read_csv(args.counts, sep="\t", index_col=0)
metadata = pd.read_csv(args.metadata, sep="\t", index_col=0)

condition = cfg["design"]["condition_column"]
min_count = cfg["filter"]["min_count"]

counts = counts.loc[:, metadata.index]

# Calcular el tamaño del grupo mas pequeño
group_sizes = metadata[condition].value_counts()
min_samples = int(group_sizes.min())

# Aplicar el filtro de expresion
keep = (counts >= min_count).sum(axis=1) >= min_samples
filtered = counts.loc[keep]

Path(args.output).parent.mkdir(parents=True, exist_ok=True)
Path(args.summary).parent.mkdir(parents=True, exist_ok=True)

filtered.to_csv(args.output, sep="\t")

summary = {
    "n_samples": len(metadata),
    "min_count": min_count,
    "min_samples": min_samples,
    "genes_initial": len(counts),
    "genes_filtered": len(filtered),
    "genes_removed": len(counts) - len(filtered)
}

pd.DataFrame([summary]).to_csv(
    args.summary, sep="\t", index=False
)

for key, value in summary.items():
    print(f"{key}: {value}")

print("Filtrado completado correctamente")
