#!/usr/bin/env bash
# Final paper set (2026-12-08): give plain SHELDON one more round (round 5) and a new finalize, resumed from
# each of its four 4-round runs (fp1A/fp1B/fp2A/fp2B-sheldon). `resume_from` restores each task's belief state,
# round counter and retrieval record; `--rounds 1` then runs exactly round 5. The old run's workspace (the
# agent's saved files) is cloned into the new run folder first, so files the old rounds wrote are still there
# (the runner only adds missing data links, it never clears a workspace). hb035 in fp1B is left out: it hit
# the 4 h cap in round 1. New tags fp<pass><half>-sheldon5; needs CLAUDE_CODE_OAUTH_TOKEN in the shell.
set -u
cd "$(dirname "$0")/.."
A="hb041,hb003,recx4bsaa5zoxy3nv,rec35farlwqz6kmy7,recav6jt6q0aa9sjs,hb023,hb052,hb038,reci6iglwiertmyyk,recbkqinqhpfdn9bq"
B="hb029,recc3vmqjrsefqw57,recmiryoehog9bvce,hb009,rec6xeqyddiz6desi,recvnlq3i6id6qqge,hb035,hb015,rechnr2wkqiqxjwlv,hb044"
B_NO_HB035="hb029,recc3vmqjrsefqw57,recmiryoehog9bvce,hb009,rec6xeqyddiz6desi,recvnlq3i6id6qqge,hb015,rechnr2wkqiqxjwlv,hb044"
CFG=configs/biomysterybench/65c_sheldon_plain_cli.yaml
mkdir -p runs/final_paper_logs
for ph in 1A 1B 2A 2B; do
  case "$ph" in 1A|2A) tasks="$A" ;; 1B) tasks="$B_NO_HB035" ;; 2B) tasks="$B" ;; esac
  old=$(ls -d runs/biomysterybench__sheldon__full__fp${ph}-sheldon__*/ | head -1); old=$(basename "$old")
  args=(-c "$CFG" --task "$tasks" -j 3 --no-cache --rounds 1 -p "resume_from=\"$old\"" --tag "fp${ph}-sheldon5")
  new=$(.venv/bin/sheldon run "${args[@]}" --dry-run 2>/dev/null | head -1)
  [ -n "$new" ] || { echo "no run id for $ph"; exit 1; }
  if [ ! -d "runs/$new/workspace" ]; then
    mkdir -p "runs/$new/workspace"
    cp -cR "runs/$old/workspace/." "runs/$new/workspace/"   # APFS clone: no extra disk
  fi
  log="runs/final_paper_logs/p${ph:0:1}_${ph:1:1}_sheldon5.log"
  echo "START $ph: $old -> $new ($log)"
  docker/biomystery/run.sh run "${args[@]}" > "$log" 2>&1 &
done
wait
echo "DONE sheldon round 5"
