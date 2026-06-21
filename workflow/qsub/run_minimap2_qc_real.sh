#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_real_qc
#$ -pe make 16
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/logs/minimap2_qc_real.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_20260621/logs/minimap2_qc_real.err

set -euo pipefail

cd /sg2/33.chenjiucheng/project/nano-cnvseq
source /sg2/33.chenjiucheng/software/miniforge3/etc/profile.d/conda.sh
conda activate nipttest

snakemake \
  -s workflow/Snakefile.minimap2_qc \
  --configfile configs/minimap2_qc_real_config.yaml \
  --cores 16 \
  --rerun-incomplete \
  -p
