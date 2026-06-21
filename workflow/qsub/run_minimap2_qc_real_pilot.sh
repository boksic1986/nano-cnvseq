#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_real_qc_pilot
#$ -pe make 16
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_pilot_20260621/logs/minimap2_qc_real_pilot.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/minimap2_qc_real_pilot_20260621/logs/minimap2_qc_real_pilot.err

set -euo pipefail

cd /sg2/33.chenjiucheng/project/nano-cnvseq
source /sg2/33.chenjiucheng/software/miniforge3/etc/profile.d/conda.sh
conda activate nipttest

snakemake \
  -s workflow/Snakefile.minimap2_qc \
  --configfile configs/minimap2_qc_real_pilot_config.yaml \
  --cores 16 \
  --rerun-incomplete \
  -p
