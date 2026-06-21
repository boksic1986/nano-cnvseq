#!/bin/bash
#$ -cwd
#$ -V
#$ -S /bin/bash
#$ -N nano_nanoplot_install
#$ -pe make 4
#$ -o /sg2/33.chenjiucheng/nano-cnvseq_test/env_setup/logs/nano_nanoplot_install.out
#$ -e /sg2/33.chenjiucheng/nano-cnvseq_test/env_setup/logs/nano_nanoplot_install.err

set -euo pipefail

/sg2/33.chenjiucheng/software/miniforge3/bin/mamba install -y -n nipttest -c conda-forge -c bioconda nanoplot
/sg2/33.chenjiucheng/software/miniforge3/bin/conda run -n nipttest NanoPlot --version
