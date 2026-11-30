"""`explore_rules_round1` adds rule lines to the round-1 explore prompt only."""

from __future__ import annotations

from sheldon.methods.sheldon.prompts import render

BASE = dict(situation="task", tools=True, executable="", seed="", first=True, n=8, limit=10, o_space=True, full=[],
            h_regions="", o_regions="", hypotheses="", observations="", evidence="", eligible="", distinct="")


def test_rules_appear_as_list_items():
    p = render("explore", **BASE, rules=["Inspect every data file first.", "Cite the output line."])
    assert "- Inspect every data file first.\n- Cite the output line." in p.system


def test_no_rules_leaves_the_prompt_unchanged():
    assert render("explore", **BASE, rules=[]).system == render("explore", **BASE).system
