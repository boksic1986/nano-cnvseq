#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_real_qc_dry
#$ -pe make 2
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/logs/minimap2_qc_real_dry_run.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/logs/minimap2_qc_real_dry_run.err

set -euo pipefail

cd /sg2/33.chenjiucheng/project/nano-cnvseq
source /sg2/33.chenjiucheng/software/miniforge3/etc/profile.d/conda.sh
conda activate nipttest

snakemake \
  -s workflow/Snakefile.minimap2_qc \
  --configfile configs/minimap2_qc_real_config.yaml \
  --cores 2 \
  --dry-run \
  -p
