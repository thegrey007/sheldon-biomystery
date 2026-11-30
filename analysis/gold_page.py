#!/usr/bin/env python
"""Results page for the gold-hint experiment, built from analysis/gold_compare.json.

    .venv/bin/python analysis/compare_gold.py && .venv/bin/python analysis/gold_page.py

Writes analysis/gold_page.html (gitignored: it carries the benchmark's answers).
Every number on the page is read from gold_compare.json; the one-line findings
quote the trace text they rest on in their tooltips.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "analysis/gold_compare.json"
OUT = ROOT / "analysis/gold_page.html"


def obs(rows: list[dict], arm: str, task: str, oid: str) -> str:
    row = next(r for r in rows if r["arm"] == arm and r["task"] == task)
    return next((o["content"] for o in row["observations"] if o["id"] == oid), "")


def hyp(rows: list[dict], arm: str, task: str, hid: str) -> str:
    row = next(r for r in rows if r["arm"] == arm and r["task"] == task)
    return next((h["statement"] for h in row["hypotheses"] if h["id"] == hid), "")


def main() -> None:
    rows = json.loads(SRC.read_text())["rows"]
    slim = [{k: v for k, v in r.items() if k != "observations"} for r in rows]
    findings = [
        {"text": "With the hint Haiku got all 4; without it, 1 of 4. Opus without the hint got 2.",
         "src": "scores.jsonl of exp100goldhaiku, exp101haikucontrol, exp097"},
        {"text": "The hint did not stop rival hypotheses: on hb041 and recx the hinted run still opened with 1 gold and 2 rivals.",
         "src": hyp(rows, "hinted", "recx4bsaa5zoxy3nv", "x2")},
        {"text": "hb003: the data refuted the hinted gold hypothesis 8 times. ITGAV and F3 are only about halved, not knocked out to zero.",
         "src": obs(rows, "hinted", "hb003", "o13")},
        {"text": "hb003: ranked by effect size, ITGAV is outside the top 20. The hint told Haiku where to look; the control chased the top genes (microRNAs) and said DICER1.",
         "src": obs(rows, "hinted", "hb003", "o16")},
        {"text": "recx: MBNL1 has no transcripts in the files. The hinted run read that absence as the knockdown; its splicing score barely separates MBNL1 (0.1429) from QKI (0.1420).",
         "src": hyp(rows, "hinted", "recx4bsaa5zoxy3nv", "x1")},
        {"text": "hb048: the control never named a drug; all 7 hypotheses were about the sample type, and it ended on choline.",
         "src": hyp(rows, "control", "hb048", "h2")},
        {"text": "3 of 8 Haiku runs lost their opening hypotheses to a malformed submit, so SHELDON skipped testing and answered from finalize alone.",
         "src": "explore.done added [] after session.recovered: hinted hb048, hinted recx, control recx"},
    ]
    data = json.dumps({"rows": slim, "findings": findings}).replace("</", "<\\/")
    OUT.write_text(TEMPLATE.replace("__DATA__", data), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


TEMPLATE = r"""<title>Gold Hint Experiment</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">
<style>
/* Layout: one narrow column of a lab notebook; scoreboard grid, then two bar panels, then the full tables. */
:root {
  --bg: #f4f6f4; --card: #ffffff; --fg: #18211d; --muted: #5b6862; --line: #dbe2de;
  --gold: #b7791f; --gold-soft: #f6e7c8; --rival: #3c6db0; --rival-soft: #dbe6f5;
  --side: #8f9b95; --side-soft: #e7ebe9; --ok: #2c7a52; --ok-soft: #d8efe2; --bad: #b83232; --bad-soft: #f6dcdc;
  --neutral: #a9b3ae; --accent: #2f5d50;
  --display: "Space Grotesk", system-ui, sans-serif; --body: "IBM Plex Sans", system-ui, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, Menlo, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #111614; --card: #19201d; --fg: #e5ebe8; --muted: #9aa8a1; --line: #2b3531;
  --gold: #e0a63e; --gold-soft: #3d3020; --rival: #73a1e0; --rival-soft: #1f2d42;
  --side: #7d8983; --side-soft: #262e2b; --ok: #5cc28c; --ok-soft: #1c3528; --bad: #ef7171; --bad-soft: #3d2121;
  --neutral: #5d6863; --accent: #7cc2ad; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #111614; --card: #19201d; --fg: #e5ebe8; --muted: #9aa8a1; --line: #2b3531;
  --gold: #e0a63e; --gold-soft: #3d3020; --rival: #73a1e0; --rival-soft: #1f2d42;
  --side: #7d8983; --side-soft: #262e2b; --ok: #5cc28c; --ok-soft: #1c3528; --bad: #ef7171; --bad-soft: #3d2121;
  --neutral: #5d6863; --accent: #7cc2ad; color-scheme: dark }
body { background: var(--bg); color: var(--fg); font: 14px/1.5 var(--body); }
.wrap { max-width: 980px; margin: 0 auto; padding-block: 28px 64px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; gap: 28px; }
h1 { font: 600 28px/1.15 var(--display); margin: 0; text-wrap: balance; }
h2 { font: 600 17px/1.3 var(--display); margin: 0; }
.sub { color: var(--muted); margin: 6px 0 0; }
.cap { color: var(--muted); font-size: 13px; margin: 2px 0 10px; }
section { display: grid; gap: 4px; min-width: 0; }
.mono { font-family: var(--mono); font-variant-numeric: tabular-nums; }
.panel { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 14px; min-width: 0; }
/* scoreboard */
.board { display: grid; grid-template-columns: 120px repeat(3, minmax(0, 1fr)); gap: 6px; }
.board .h { font: 500 12px var(--mono); color: var(--muted); text-transform: uppercase; letter-spacing: .05em; padding: 4px 6px; }
.board .t { font: 500 13px var(--mono); padding: 10px 6px; align-self: center; overflow-wrap: anywhere; }
.board .t small { display: block; color: var(--muted); font: 12px var(--body); }
.cell { border-radius: 8px; padding: 9px 10px; display: grid; gap: 2px; cursor: default; border: 1px solid transparent; }
.cell.ok { background: var(--ok-soft); } .cell.bad { background: var(--bad-soft); }
.cell:hover, .cell:focus-visible { border-color: var(--fg); outline: none; }
.cell .a { font-weight: 600; overflow-wrap: anywhere; }
.cell .a::before { content: "✓ "; color: var(--ok); } .cell.bad .a::before { content: "✗ "; color: var(--bad); }
.cell .m { font: 12px var(--mono); color: var(--muted); }
.flag { font: 11px var(--mono); color: var(--fg); background: var(--card); border-radius: 4px; padding: 0 5px; justify-self: start; }
.board .tot { font: 500 12px var(--mono); color: var(--muted); padding: 2px 10px; }
/* findings */
ol.find { margin: 0; padding-left: 20px; display: grid; gap: 6px; }
ol.find li { cursor: help; } ol.find li:hover { color: var(--accent); }
/* controls */
.ctl { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 8px; }
.seg { display: inline-flex; border: 1px solid var(--line); border-radius: 7px; overflow: hidden; }
.seg button, .chip { font: 500 12px var(--body); background: var(--card); color: var(--fg); border: 0; padding: 5px 10px; cursor: pointer; }
.seg button + button { border-left: 1px solid var(--line); }
.seg button[aria-pressed="true"] { background: var(--fg); color: var(--bg); }
button:focus-visible, select:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
select { font: 12px var(--body); padding: 4px 6px; border-radius: 6px; border: 1px solid var(--line); background: var(--card); color: var(--fg); }
.legend { display: flex; gap: 12px; flex-wrap: wrap; font-size: 12px; color: var(--muted); }
.sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }
/* bars */
.bars { display: grid; gap: 14px; }
.bt { font: 500 12px var(--mono); margin-bottom: 4px; }
.brow { display: grid; grid-template-columns: 64px minmax(0, 1fr) 28px; gap: 8px; align-items: center; margin: 2px 0; }
.brow .lab { font: 12px var(--mono); color: var(--muted); }
.track { display: flex; height: 16px; background: var(--side-soft); border-radius: 3px; overflow: hidden; }
.seg-b { height: 100%; } .seg-b:hover { filter: brightness(1.15); }
.brow .n { font: 12px var(--mono); color: var(--muted); text-align: right; }
.empty { font: 11px var(--mono); color: var(--muted); padding-left: 6px; line-height: 16px; }
.two { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }
/* tables */
.tw { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; background: var(--card); }
table { border-collapse: collapse; width: 100%; font-size: 13px; }
th, td { text-align: left; padding: 7px 9px; border-bottom: 1px solid var(--line); vertical-align: top; }
th { font: 500 12px var(--mono); color: var(--muted); cursor: pointer; white-space: nowrap; user-select: none; position: sticky; top: 0; background: var(--card); }
th[aria-sort="ascending"]::after { content: " ↑"; } th[aria-sort="descending"]::after { content: " ↓"; }
td.num { font-family: var(--mono); font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
td.st { min-width: 280px; color: var(--muted); }
tr:last-child td { border-bottom: 0; }
.pill { display: inline-block; font: 500 11px var(--mono); padding: 1px 7px; border-radius: 99px; white-space: nowrap; }
.pill.gold { background: var(--gold-soft); color: var(--gold); } .pill.rival { background: var(--rival-soft); color: var(--rival); }
.pill.side { background: var(--side-soft); color: var(--muted); }
.pill.yes { background: var(--ok-soft); color: var(--ok); } .pill.no { background: var(--bad-soft); color: var(--bad); }
.pill.lost { background: var(--bad-soft); color: var(--bad); }
#tip { position: fixed; z-index: 20; max-width: 380px; background: var(--fg); color: var(--bg); padding: 8px 10px; border-radius: 7px;
  font-size: 12px; line-height: 1.45; pointer-events: none; box-shadow: 0 4px 16px rgba(0,0,0,.18); }
@media (max-width: 640px) {
  .board { grid-template-columns: 76px repeat(3, minmax(0, 1fr)); gap: 4px; }
  .cell { padding: 7px; } .cell .m { font-size: 11px; }
}
@media (prefers-reduced-motion: no-preference) { .seg-b { transition: filter .12s; } }
</style>

<div class="wrap">
  <header>
    <h1>Gold Hint Experiment</h1>
    <p class="sub">SHELDON on Haiku 4.5 at $2.50 per task, 4 BioMysteryBench tasks: answer in the prompt (hinted) vs. no hint (control), with the original Opus run (exp097) for reference.</p>
  </header>

  <section>
    <h2>Scoreboard</h2>
    <p class="cap">Green is graded right by the Opus judge. Hover a cell for the judge's reason.</p>
    <div class="board" id="board"></div>
  </section>

  <section>
    <h2>What we learned</h2>
    <p class="cap">Hover a line for the trace text behind it.</p>
    <ol class="find" id="find"></ol>
  </section>

  <section>
    <h2>Which way the hypotheses pointed</h2>
    <p class="cap">Gold names the benchmark answer, rival names a different one, side names none. Hover a bar segment for the hypotheses.</p>
    <div class="ctl">
      <div class="seg" id="hsel">
        <button type="button" id="h-open" data-v="open" aria-pressed="true">Opening 3</button>
        <button type="button" id="h-all" data-v="all" aria-pressed="false">Every hypothesis</button>
      </div>
      <div class="legend"><span><i class="sw" style="background:var(--gold)"></i>gold</span><span><i class="sw" style="background:var(--rival)"></i>rival</span><span><i class="sw" style="background:var(--side)"></i>side</span></div>
    </div>
    <div class="two" id="hbars"></div>
  </section>

  <section>
    <h2>What the evidence said about the gold hypotheses</h2>
    <p class="cap">Each observation's verdict on each gold hypothesis. Empty means no gold hypothesis was tested.</p>
    <div class="legend" style="margin-bottom:8px"><span><i class="sw" style="background:var(--ok)"></i>supports</span><span><i class="sw" style="background:var(--bad)"></i>refutes</span><span><i class="sw" style="background:var(--neutral)"></i>neutral</span></div>
    <div class="two" id="vbars"></div>
  </section>

  <section>
    <h2>Every hypothesis</h2>
    <p class="cap">Hand-labelled. "Tested in" is the round a local test ran on it; "final status" is where exploit left it, so tested-then-shelved shows as shelved. Click a header to sort.</p>
    <div class="ctl">
      <select id="f-arm" aria-label="Arm"><option value="">All arms</option></select>
      <select id="f-task" aria-label="Task"><option value="">All tasks</option></select>
      <select id="f-lab" aria-label="Label"><option value="">All labels</option><option>gold</option><option>rival</option><option>side</option></select>
      <span class="cap" id="hcount" style="margin:0"></span>
    </div>
    <div class="tw"><table id="htab"></table></div>
  </section>

  <section>
    <h2>How each run spent its budget</h2>
    <p class="cap">"Cmds before H" is shell commands run before the first hypotheses were filed.</p>
    <div class="tw"><table id="ptab"></table></div>
  </section>
</div>
<div id="tip" hidden></div>

<script type="application/json" id="data">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const R = D.rows, ARMS = ['hinted', 'control', 'opus'];
const TASKS = ['hb041', 'hb048', 'hb003', 'recx4bsaa5zoxy3nv'];
const SHORT = t => t.startsWith('recx') ? 'recx' : t;
const ARMN = { hinted: 'Haiku + hint', control: 'Haiku, no hint', opus: 'Opus, no hint' };
const get = (a, t) => R.find(r => r.arm === a && r.task === t);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tip = document.getElementById('tip');
function bindTip(el, html) {
  const show = e => { tip.innerHTML = html(); tip.hidden = false; move(e); };
  const move = e => { if (!e || e.clientX == null) { const b = el.getBoundingClientRect(); e = { clientX: b.left, clientY: b.bottom }; }
    const w = tip.offsetWidth, h = tip.offsetHeight;
    let x = e.clientX + 14, y = e.clientY + 14;
    if (x + w > innerWidth - 8) x = Math.max(8, innerWidth - w - 8);
    if (y + h > innerHeight - 8) y = Math.max(8, e.clientY - h - 10);
    tip.style.left = x + 'px'; tip.style.top = y + 'px'; };
  el.addEventListener('mouseenter', show); el.addEventListener('mousemove', move);
  el.addEventListener('mouseleave', () => tip.hidden = true);
  el.addEventListener('focus', () => show()); el.addEventListener('blur', () => tip.hidden = true);
}

// scoreboard
const board = document.getElementById('board');
board.insertAdjacentHTML('beforeend', '<div class="h"></div>' + ARMS.map(a => `<div class="h">${ARMN[a]}</div>`).join(''));
for (const t of TASKS) {
  const was = get('opus', t)?.exp097;
  board.insertAdjacentHTML('beforeend', `<div class="t">${SHORT(t)}<small>Opus got it ${was}</small></div>`);
  for (const a of ARMS) {
    const r = get(a, t), d = document.createElement('div');
    if (!r) { d.className = 'cell'; board.append(d); continue; }
    d.className = 'cell ' + (r.correct ? 'ok' : 'bad'); d.tabIndex = 0;
    const flags = [r.explore_submit_lost ? 'no hypotheses tested' : '', r.compare_ran ? '' : 'no comparison'].filter(Boolean);
    d.innerHTML = `<span class="a">${esc(r.answer)}</span><span class="m">conf ${r.confidence ?? '–'} · $${r.cost_usd.toFixed(2)} · ${r.rounds} rnd</span>` +
      (r.explore_submit_lost ? '<span class="flag">explore lost</span>' : '');
    bindTip(d, () => `<b>${ARMN[a]} · ${SHORT(t)}</b><br>${esc(r.judge_reason)}<br><br>stop: ${esc(r.stop)}${flags.length ? '<br>' + flags.join(', ') : ''}`);
    board.append(d);
  }
}
board.insertAdjacentHTML('beforeend', '<div class="h">total</div>' + ARMS.map(a => {
  const rs = R.filter(r => r.arm === a); const c = rs.filter(r => r.correct).length;
  return `<div class="tot">${c}/${rs.length} right · $${rs.reduce((s, r) => s + r.cost_usd, 0).toFixed(2)}</div>`;
}).join(''));

// findings
const find = document.getElementById('find');
for (const f of D.findings) { const li = document.createElement('li'); li.tabIndex = 0; li.textContent = f.text; bindTip(li, () => esc(f.src)); find.append(li); }

// bars
function barRow(label, parts, total, tipFor) {
  const row = document.createElement('div'); row.className = 'brow';
  row.innerHTML = `<span class="lab">${label}</span><div class="track"></div><span class="n">${total}</span>`;
  const tr = row.querySelector('.track'), sum = parts.reduce((s, p) => s + p.n, 0);
  if (!sum) tr.innerHTML = '<span class="empty">none</span>';
  const scale = Math.max(sum, total);
  for (const p of parts) if (p.n) {
    const s = document.createElement('div'); s.className = 'seg-b'; s.style.width = (100 * p.n / scale) + '%'; s.style.background = p.color;
    bindTip(s, () => tipFor(p)); tr.append(s);
  }
  return row;
}
let hmode = 'open';
function drawH() {
  const box = document.getElementById('hbars'); box.innerHTML = '';
  const maxN = Math.max(...R.map(r => hmode === 'open' ? r.opening_total : r.n_hypotheses));
  for (const t of TASKS) {
    const g = document.createElement('div'); g.className = 'panel';
    g.innerHTML = `<div class="bt">${SHORT(t)}</div>`;
    for (const a of ARMS) {
      const r = get(a, t); if (!r) continue;
      const hs = r.hypotheses.filter(h => hmode === 'all' || (h.round === 1 && !h.parent));
      const parts = ['gold', 'rival', 'side'].map(l => ({ l, n: hs.filter(h => h.label.startsWith(l)).length,
        color: `var(--${l})`, hs: hs.filter(h => h.label.startsWith(l)) }));
      g.append(barRow(a, parts, maxN, p => `<b>${p.n} ${p.l}</b>` + p.hs.map(h => `<br>${h.id}${h.status === 'lost' ? ' (lost)' : ''}: ${esc(h.why)}`).join('')));
      g.lastChild.querySelector('.n').textContent = hs.length;
    }
    box.append(g);
  }
}
document.querySelectorAll('#hsel button').forEach(b => b.addEventListener('click', () => {
  hmode = b.dataset.v; document.querySelectorAll('#hsel button').forEach(x => x.setAttribute('aria-pressed', x === b)); drawH(); }));
drawH();
(function drawV() {
  const box = document.getElementById('vbars');
  const maxN = Math.max(...R.map(r => r.gold_verdicts.supports + r.gold_verdicts.refutes + r.gold_verdicts.neutral), 1);
  for (const t of TASKS) {
    const g = document.createElement('div'); g.className = 'panel'; g.innerHTML = `<div class="bt">${SHORT(t)}</div>`;
    for (const a of ARMS) {
      const r = get(a, t); if (!r) continue; const v = r.gold_verdicts;
      const parts = [['supports', 'ok'], ['refutes', 'bad'], ['neutral', 'neutral']].map(([k, c]) => ({ k, n: v[k], color: `var(--${c})` }));
      g.append(barRow(a, parts, maxN, p => `<b>${p.n} ${p.k}</b> on gold hypotheses (${r.n_gold} of them)`));
      g.lastChild.querySelector('.n').textContent = v.supports + v.refutes + v.neutral;
    }
    box.append(g);
  }
})();

// sortable table helper
function table(el, cols, rows) {
  let key = null, dir = 1;
  function render() {
    const rs = key ? [...rows()].sort((x, y) => { const a = x[key], b = y[key];
      return (typeof a === 'number' && typeof b === 'number' ? a - b : String(a ?? '').localeCompare(String(b ?? ''), undefined, { numeric: true })) * dir; }) : rows();
    el.innerHTML = '<thead><tr>' + cols.map(c => `<th data-k="${c.k}" tabindex="0"${c.k === key ? ` aria-sort="${dir > 0 ? 'ascending' : 'descending'}"` : ''}>${c.h}</th>`).join('') +
      '</tr></thead><tbody>' + rs.map(r => '<tr>' + cols.map(c => `<td class="${c.cls || ''}">${c.f ? c.f(r) : esc(r[c.k])}</td>`).join('') + '</tr>').join('') + '</tbody>';
    el.querySelectorAll('th').forEach(th => { const go = () => { const k = th.dataset.k; dir = key === k ? -dir : 1; key = k; render(); };
      th.addEventListener('click', go); th.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } }); });
    return rs.length;
  }
  return render;
}
const H = R.flatMap(r => r.hypotheses.map(h => ({ ...h, arm: r.arm, task: SHORT(r.task), task_full: r.task, tested: h.tested_in.join(',') || 'z' })));
const fa = document.getElementById('f-arm'), ft = document.getElementById('f-task'), fl = document.getElementById('f-lab');
ARMS.forEach(a => fa.insertAdjacentHTML('beforeend', `<option value="${a}">${ARMN[a]}</option>`));
TASKS.forEach(t => ft.insertAdjacentHTML('beforeend', `<option value="${SHORT(t)}">${SHORT(t)}</option>`));
const hrows = () => H.filter(h => (!fa.value || h.arm === fa.value) && (!ft.value || h.task === ft.value) && (!fl.value || h.label === fl.value));
const drawHT = table(document.getElementById('htab'), [
  { k: 'arm', h: 'arm' }, { k: 'task', h: 'task' }, { k: 'id', h: 'id' }, { k: 'round', h: 'rnd', cls: 'num' },
  { k: 'parent', h: 'from' }, { k: 'tested', h: 'tested in', f: h => h.tested_in.length ? 'r' + h.tested_in.join(', r') : '<span style="color:var(--muted)">never</span>' },
  { k: 'status', h: 'final status', f: h => h.status === 'lost' ? '<span class="pill lost">lost</span>' : esc(h.status) },
  { k: 'label', h: 'label', f: h => `<span class="pill ${h.label.replace('?', '')}">${esc(h.label)}</span>` },
  { k: 'why', h: 'why' }, { k: 'statement', h: 'statement', cls: 'st' },
], hrows);
const refreshH = () => { document.getElementById('hcount').textContent = drawHT() + ' hypotheses'; };
[fa, ft, fl].forEach(s => s.addEventListener('change', refreshH)); refreshH();

const P = R.map(r => ({ ...r, task: SHORT(r.task), tpr: r.tested_per_round.join(' / ') }));
table(document.getElementById('ptab'), [
  { k: 'arm', h: 'arm' }, { k: 'task', h: 'task' },
  { k: 'correct', h: 'right', f: r => `<span class="pill ${r.correct ? 'yes' : 'no'}">${r.correct ? 'yes' : 'no'}</span>` },
  { k: 'cost_usd', h: '$', cls: 'num', f: r => r.cost_usd.toFixed(2) }, { k: 'rounds', h: 'rounds', cls: 'num' },
  { k: 'commands', h: 'cmds', cls: 'num' }, { k: 'commands_before_first_hypotheses', h: 'cmds before H', cls: 'num' },
  { k: 'n_hypotheses', h: 'hyps', cls: 'num' }, { k: 'tpr', h: 'tested per round', cls: 'num' }, { k: 'compare_ran', h: 'compared', f: r => r.compare_ran ? 'yes' : 'no' },
  { k: 'explore_submit_lost', h: 'explore lost', f: r => r.explore_submit_lost ? '<span class="pill lost">yes</span>' : '' },
  { k: 'stop', h: 'stop' },
], () => P)();
</script>
"""

if __name__ == "__main__":
    main()
