#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_bamqc_run
#$ -pe make 8
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc/logs/bam_qc_run.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/bam_qc/logs/bam_qc_run.err

set -euo pipefail

cd /sg2/33.chenjiucheng/project/nano-cnvseq
eval "$(/sg2/33.chenjiucheng/software/miniforge3/bin/conda shell.bash hook)"
conda activate nipttest

snakemake \
  -s workflow/Snakefile \
  --configfile configs/bam_qc_config.yaml \
  --cores 8 \
  --rerun-incomplete \
  -p
