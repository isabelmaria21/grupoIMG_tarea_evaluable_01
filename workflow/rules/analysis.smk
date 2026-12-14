rule prepare_data:
    input:
        counts=config["data"]["counts"],
        metadata=config["data"]["metadata"],
        cfg="config/config.yaml"
    output:
        counts="results/prepared/counts.tsv",
        metadata="results/prepared/metadata.tsv"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/prepare_data.log"
    benchmark:
        "benchmarks/prepare_data.tsv"
    threads: 1
    script:
        "../scripts/prepare_data.py"


rule filter_genes:
    input:
        counts=lambda wc: (
            "results/prepared/counts.tsv"
            if wc.subset == "full"
            else f"results/{wc.subset}/counts.tsv"
        ),
        metadata=lambda wc: (
            "results/prepared/metadata.tsv"
            if wc.subset == "full"
            else f"results/{wc.subset}/metadata.tsv"
        ),
        cfg="config/config.yaml"
    output:
        counts="results/{subset}/counts_filtered.tsv",
        summary="results/{subset}/filter_summary.tsv"
    wildcard_constraints:
        subset="full|n[0-9]+_s[0-9]+"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/{subset}/filter_genes.log"
    benchmark:
        "benchmarks/{subset}/filter_genes.tsv"
    threads: 1
    script:
        "../scripts/filter_genes.py"


rule differential_expression:
    input:
        counts="results/{subset}/counts_filtered.tsv",
        metadata=lambda wc: (
            "results/prepared/metadata.tsv"
            if wc.subset == "full"
            else f"results/{wc.subset}/metadata.tsv"
        ),
        cfg="config/config.yaml"
    output:
        all="results/{subset}/deseq2_all_results.tsv",
        significant="results/{subset}/deseq2_significant.tsv",
        de="results/{subset}/deseq2_de.tsv",
        up="results/{subset}/genes_up.tsv",
        down="results/{subset}/genes_down.tsv",
        summary="results/{subset}/de_summary.tsv"
    wildcard_constraints:
        subset="full|n[0-9]+_s[0-9]+"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/{subset}/deseq2.log"
    benchmark:
        "benchmarks/{subset}/deseq2.tsv"
    threads: 2
    script:
        "../scripts/run_deseq2.py"


rule plot_expression:
    input:
        results="results/full/deseq2_all_results.tsv",
        cfg="config/config.yaml"
    output:
        volcano="results/full/plot_volcano.png",
        ma="results/full/plot_ma.png"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/full/plots.log"
    benchmark:
        "benchmarks/full/plots.tsv"
    threads: 1
    script:
        "../scripts/plot_de.py"
