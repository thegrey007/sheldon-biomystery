#!/bin/bash
#SBATCH -p john
#SBATCH --account=nlp
#SBATCH -c 8
#SBATCH --mem=24G
#SBATCH -t 0-06:00:00
#SBATCH -o runs/logs/%x-%j.out
# One ORCA sweep config on its own john node:  sbatch --export=ALL,CFG=N -J orca5-cfgN configs/orca5_sweep/orca5_sweep.sbatch
cd "$SLURM_SUBMIT_DIR"
export PATH=/nlp/scr/pshethia/grill/bin:$HOME/.local/bin:$PATH   # codex 0.128; bwrap for the sandbox
echo "config $CFG on $(hostname) since $(date)"
.venv/bin/python -m sheldon.cli run -c configs/orca5_sweep/orca5_cfg$CFG.yaml
echo "done $(date)"
