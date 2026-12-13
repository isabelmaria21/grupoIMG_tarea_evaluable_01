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
        counts="results/prepared/counts.tsv",
        metadata="results/prepared/metadata.tsv",
        cfg="config/config.yaml"
    output:
        counts="results/full/counts_filtered.tsv",
        summary="results/full/filter_summary.tsv"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/full/filter_genes.log"
    benchmark:
        "benchmarks/full/filter_genes.tsv"
    threads: 1
    script:
        "../scripts/filter_genes.py"


rule differential_expression:
    input:
        counts="results/full/counts_filtered.tsv",
        metadata="results/prepared/metadata.tsv",
        cfg="config/config.yaml"
    output:
        all="results/full/deseq2_all_results.tsv",
        significant="results/full/deseq2_significant.tsv",
        de="results/full/deseq2_de.tsv",
        up="results/full/genes_up.tsv",
        down="results/full/genes_down.tsv",
        summary="results/full/de_summary.tsv"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/full/deseq2.log"
    benchmark:
        "benchmarks/full/deseq2.tsv"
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
