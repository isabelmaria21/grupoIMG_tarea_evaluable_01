rule functional_enrichment:
    input:
        genes="results/{subset}/genes_{direction}.tsv",
        config="config/config.yaml",
        script="workflow/scripts/run_enrichment.py"
    output:
        "results/{subset}/enrichment/{direction}_{library}.tsv"
    wildcard_constraints:
        subset="full|n(3|5|10|20)_s[1-5]",
        direction="up|down",
        library="go_bp|reactome"
    conda:
        "../envs/analysis.yaml"
    log:
        "logs/{subset}/enrichment/{direction}_{library}.log"
    benchmark:
        "benchmarks/{subset}/enrichment/{direction}_{library}.tsv"
    threads: 1
    shell:
        """
        python {input.script} \
            --genes {input.genes} \
            --library {wildcards.library} \
            --config {input.config} \
            --output {output} > {log} 2>&1
        """
