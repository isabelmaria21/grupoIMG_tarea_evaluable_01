# grupoIMG_tarea_evaluable_01

## Estabilidad del análisis diferencial de RNA-seq con Snakemake

### 1. Objetivo

El objetivo de este proyecto es evaluar cómo influye el tamaño muestral en la estabilidad del análisis de expresión diferencial de RNA-seq, utilizando un flujo de trabajo automatizado y reproducible mediante Snakemake.

Se compara el análisis del conjunto completo de muestras con diferentes submuestreos equilibrados entre las condiciones tumorales y normales.

### 2. Requisitos

- Linux o Windows con WSL.
- Conda o Miniconda.
- Snakemake.
- Python.
- Conexión a Internet para el enriquecimiento funcional mediante Enrichr.
- Graphviz para la generación del grafo de reglas.

Las dependencias del análisis se gestionan mediante los entornos Conda definidos en el proyecto.

### 3. Instalación y ejecución

Crear el entorno de trabajo:

```bash
conda env create -f environment.yml
conda activate tarea_evaluable_01
```

Realizar una simulación del flujo:

```bash
snakemake --cores 2 --use-conda -n
```

Ejecutar el análisis completo:

```bash
snakemake --cores 2 --use-conda
```

### 4. Estructura del repositorio

```text
grupoIMG_tarea_evaluable_01/
├── config/
├── data/
├── docs/
├── workflow/
│   ├── Snakefile
│   ├── rules/
│   ├── scripts/
│   └── envs/
├── results/
├── logs/
├── benchmarks/
├── environment.yml
└── README.md
```

### 5. Metodología

El flujo de trabajo incluye las siguientes etapas:

1. Preparación y validación de los datos.
2. Filtrado de genes con baja expresión.
3. Análisis de expresión diferencial mediante PyDESeq2.
4. Submuestreo equilibrado y reproducible.
5. Análisis diferencial de los subconjuntos.
6. Enriquecimiento funcional mediante GSEApy y Enrichr.
7. Cálculo de métricas de estabilidad.
8. Representación gráfica de los resultados.
9. Evaluación del rendimiento computacional.

### 6. Configuración

Los parámetros del análisis se encuentran en `config/config.yaml`.

Se utilizan los siguientes parámetros:

| Parámetro | Valor |
|---|---|
| Tamaños muestrales por condición | 3, 5, 10 y 20 |
| Semillas | 1, 2, 3, 4 y 5 |
| Número de submuestreos | 20 |
| Umbral de significación | 0.05 |
| Umbral absoluto de log2FoldChange | 1 |
| Bibliotecas funcionales | GO Biological Process 2023 y Reactome 2022 |

El uso de semillas permite reproducir los submuestreos realizados.

### 7. Métricas de estabilidad

Se utiliza el análisis del conjunto completo como referencia para evaluar los subconjuntos.

- **n_de:** número de genes diferencialmente expresados.
- **Sensitivity:** proporción de genes DE de referencia recuperados.
- **FDP:** proporción de genes DE del subconjunto que no aparecen en la referencia.
- **Jaccard:** similitud entre los conjuntos de genes DE.
- **Spearman:** correlación de los valores de log2FoldChange de los genes comunes a ambos análisis.

La FDP se interpreta respecto al conjunto completo utilizado como referencia y no como una estimación directa de la FDR estadística.

### 8. Resultados

Los resultados se generan automáticamente en el directorio `results/`.

| Archivo | Descripción |
|---|---|
| results/full/ | Resultados del análisis completo |
| results/n*_s*/ | Resultados de los submuestreos |
| results/summary/metrics.tsv | Métricas de estabilidad |
| results/summary/n_de.tsv | Número de genes DE |
| results/summary/metrics.png | Representación de las métricas |
| results/summary/runtime.tsv | Tiempos de ejecución |
| results/summary/runtime.png | Rendimiento computacional |

Los resultados de enriquecimiento funcional se almacenan en los correspondientes subdirectorios `enrichment/`.

Los registros de ejecución y los benchmarks se almacenan en `logs/` y `benchmarks/`, respectivamente.

### 9. Grafo del flujo de trabajo

![Grafo de reglas de Snakemake](docs/rulegraph.png)

Para regenerar el grafo:

```bash
snakemake --rulegraph | dot -Tpng > docs/rulegraph.png
```

### 10. Reproducibilidad

El flujo de trabajo utiliza reglas reutilizables, parámetros centralizados, semillas definidas y entornos Conda para facilitar la reproducibilidad del análisis.

Snakemake gestiona automáticamente las dependencias entre las diferentes etapas y permite ejecutar el análisis completo mediante un único comando.

### 11. Datos de entrada

Los datos originales están disponibles en el aula virtual de la asignatura.

Antes de ejecutar el flujo, deben colocarse en:

- data/raw/counts.csv.gz
- data/raw/metadata.csv.gz

Los datos originales no se incluyen en el repositorio de GitHub.
### 12. Autoría y contribuciones

Proyecto realizado individualmente por Isabel María Gázquez.

La autora ha participado en todas las etapas del proyecto:

- Configuración del repositorio y entornos Conda.
- Bloque A: preparación de datos y expresión diferencial.
- Bloque B: submuestreos y enriquecimiento funcional.
- Cálculo de métricas de estabilidad.
- Evaluación del rendimiento computacional.
- Generación de figuras y documentación.
- Automatización e integración del flujo mediante Snakemake.
- Validación del flujo de trabajo.
