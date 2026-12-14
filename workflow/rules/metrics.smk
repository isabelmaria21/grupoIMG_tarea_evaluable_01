rule calculate_metrics:
    input:
        full="results/full/deseq2_all_results.tsv",
        subsets=expand(
            "results/n{n}_s{seed}/deseq2_all_results.tsv",
            n=config["subsampling"]["sizes"],
            seed=config["subsampling"]["seeds"]
        )
    output:
        metrics="results/summary/metrics.tsv",
        n_de="results/summary/n_de.tsv"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/summary/metrics.log"
    benchmark:
        "benchmarks/summary/metrics.tsv"
    threads: 1
    script:
        "../scripts/calculate_metrics.py"
rule plot_metrics:
    input:
        "results/summary/metrics.tsv"
    output:
        "results/summary/metrics.png"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/summary/plot_metrics.log"
    threads: 1
    script:
        "../scripts/plot_metrics.py"

rule plot_runtime:
    input:
        expand(
            "benchmarks/n{n}_s{seed}/deseq2.tsv",
            n=config["subsampling"]["sizes"],
            seed=config["subsampling"]["seeds"]
        )
    output:
        table="results/summary/runtime.tsv",
        plot="results/summary/runtime.png"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/summary/plot_runtime.log"
    threads: 1
    script:
        "../scripts/plot_runtime.py"
