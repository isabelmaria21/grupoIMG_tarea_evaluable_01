rule subsample_data:
    input:
        counts="results/prepared/counts.tsv",
        metadata="results/prepared/metadata.tsv",
        cfg="config/config.yaml"
    output:
        counts="results/n{n}_s{seed}/counts.tsv",
        metadata="results/n{n}_s{seed}/metadata.tsv"
    wildcard_constraints:
        n="3|5|10|20",
        seed="[1-5]"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/n{n}_s{seed}/subsampling.log"
    benchmark:
        "benchmarks/n{n}_s{seed}/subsampling.tsv"
    threads: 1
    shell:
        """
        python workflow/scripts/subsample_data.py --counts {input.counts:q} --metadata {input.metadata:q} --config {input.cfg:q} --n {wildcards.n} --seed {wildcards.seed} --output-counts {output.counts:q} --output-metadata {output.metadata:q} > {log:q} 2>&1
        """


rule filter_subset:
    input:
        counts="results/n{n}_s{seed}/counts.tsv",
        metadata="results/n{n}_s{seed}/metadata.tsv",
        cfg="config/config.yaml"
    output:
        counts="results/n{n}_s{seed}/counts_filtered.tsv",
        summary="results/n{n}_s{seed}/filter_summary.tsv"
    wildcard_constraints:
        n="3|5|10|20",
        seed="[1-5]"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/n{n}_s{seed}/filter_genes.log"
    benchmark:
        "benchmarks/n{n}_s{seed}/filter_genes.tsv"
    threads: 1
    script:
        "../scripts/filter_genes.py"


rule differential_expression_subset:
    input:
        counts="results/n{n}_s{seed}/counts_filtered.tsv",
        metadata="results/n{n}_s{seed}/metadata.tsv",
        cfg="config/config.yaml"
    output:
        all="results/n{n}_s{seed}/deseq2_all_results.tsv",
        significant="results/n{n}_s{seed}/deseq2_significant.tsv",
        de="results/n{n}_s{seed}/deseq2_de.tsv",
        up="results/n{n}_s{seed}/genes_up.tsv",
        down="results/n{n}_s{seed}/genes_down.tsv",
        summary="results/n{n}_s{seed}/de_summary.tsv"
    wildcard_constraints:
        n="3|5|10|20",
        seed="[1-5]"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/n{n}_s{seed}/deseq2.log"
    benchmark:
        "benchmarks/n{n}_s{seed}/deseq2.tsv"
    threads: 2
    script:
        "../scripts/run_deseq2.py"
