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


