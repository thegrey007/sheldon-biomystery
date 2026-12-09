#!/usr/bin/env bash
# Final paper set (2026-12-08): run arms on one half of the 20 tasks, one pass, all arms side by side.
#   scripts/final_paper_runs.sh <pass 1|2> <half A|B> <arm> [<arm> ...]
# arms: 76a 76b direct sheldon 75. Each arm is its own container and run folder
# (tag fp<pass>-<arm>), fresh (--no-cache), 3 tasks at a time. Needs CLAUDE_CODE_OAUTH_TOKEN in the shell.
set -u
cd "$(dirname "$0")/.."
A="hb041,hb003,recx4bsaa5zoxy3nv,rec35farlwqz6kmy7,recav6jt6q0aa9sjs,hb023,hb052,hb038,reci6iglwiertmyyk,recbkqinqhpfdn9bq"
B="hb029,recc3vmqjrsefqw57,recmiryoehog9bvce,hb009,rec6xeqyddiz6desi,recvnlq3i6id6qqge,hb035,hb015,rechnr2wkqiqxjwlv,hb044"
pass="$1"; half="$2"; shift 2
tasks=$([ "$half" = A ] && echo "$A" || echo "$B")
mkdir -p runs/final_paper_logs
for arm in "$@"; do
  case "$arm" in
    76a) cfg=76a_list_explore_cli ;;
    76b) cfg=76b_list_explore_judge_add_cli ;;
    direct) cfg=66c_direct_cli ;;
    sheldon) cfg=65c_sheldon_plain_cli ;;
    75) cfg=75_free_mcq_fixed_list_cli ;;
    *) echo "unknown arm $arm"; exit 1 ;;
  esac
  log="runs/final_paper_logs/p${pass}_${half}_${arm}.log"
  echo "START p$pass $half $arm -> $log"
  docker/biomystery/run.sh run -c "configs/biomysterybench/$cfg.yaml" --task "$tasks" -j 3 --no-cache \
    --tag "fp${pass}${half}-${arm}" > "$log" 2>&1 &
done
wait
echo "BLOCK DONE p$pass $half: $*"
