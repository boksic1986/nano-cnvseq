#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_bamqc_agg
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc/logs/rerun_aggregate.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc/logs/rerun_aggregate.err

set -euo pipefail

cd /sg2/33.chenjiucheng/project/nano-cnvseq
eval "$(/sg2/33.chenjiucheng/software/miniforge3/bin/conda shell.bash hook)"
conda activate nipttest

snakemake \
  -s workflow/Snakefile \
  --configfile configs/bam_qc_config.yaml \
  --cores 1 \
  --forcerun aggregate_bam_qc \
  -p
