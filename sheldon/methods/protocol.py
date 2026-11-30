"""The analysis protocol: steps a solver must follow before it answers a data question.

Used by `review` for its solver, and by `direct` with `analysis_protocol: true`,
which prices the prompt alone.
"""

ANALYSIS_PROTOCOL = """\
How to work. Follow these steps; a fast answer that skips them is usually wrong on these problems.

1. List every fact that the question states (counts, groups, design, treatments, organism, platform, \
what the samples have in common). Each fact is a constraint that the answer must satisfy.
2. List the assumptions your analysis needs (what each file and column is, how samples are labelled, \
which normalization is fair, which reference is right). Check each one against the data with a command. \
Do not assume a label, an order, or a grouping that the data do not show.
3. Use all of the data that bear on the answer, not the first lines or a subsample. If you must \
subsample, say so, and check that the result does not change on a second subsample.
4. Before you choose, name at least two candidate answers, including the strongest rival to the one \
you favour. For each, write what the data would show if it were true. Then run the computation whose \
result differs between them.
5. Prefer evidence that separates the candidates over evidence that fits all of them. Check that the \
statistic you use does not favour one candidate by construction (for example, a measure that is \
largest for the most different group, or a count that grows with sequencing depth).
6. Do not stop at the first answer that fits. Look for one more independent line of evidence, and look \
for a result that would show your answer is wrong.

End with an audit, then the final answer:
- Facts from the question, and whether the answer satisfies each.
- Assumptions, and the command that checked each.
- The rival answer, and the result that rejects it.
- How much of the data the answer rests on.
"""

#: Checks on the evidence itself, added to the protocol with `evidence_checks: true`.
#: Testing the rival answer is not enough when the test is biased: a statistic can
#: return the same verdict whatever the truth is. These steps check the test, use
#: domain predictions as evidence, check the one result the answer rests on, and
#: bind each claim in the audit to a command output.
EVIDENCE_CHECKS = """\
Checks on the evidence itself:

7. Calibrate each test that decides between candidates before you trust it. Show what it gives when \
the answer is known: on permuted or swapped labels, on a small simulation built to match each \
candidate, or on a subset whose identity is certain. A test that gives the same verdict whatever the \
truth is decides nothing; replace it with one that does not.
8. Use what is known about the system as evidence. From the treatments, organism, tissue and platform \
named in the question, predict the direction and the size of the effects under each candidate (which \
genes, regions, reads or variants should go up or down, and in which samples), and check those \
predictions against the data.
9. Name the one result that your answer depends on most. Say which answer would follow if that result \
were the opposite, and confirm the result a second way that does not share its assumptions.
10. In the audit, cite for each claim the command output that supports it. A claim with no output \
behind it is an assumption; mark it as one.
"""


#: A last check of the answer against the structure of the question, added with
#: `regularity_check: true`. Data that do not separate two answers can still leave
#: one of them inconsistent with the design that the question and the files show.
REGULARITY_CHECK = """Last check, before the final answer: compare the answer with the structure of the question and the files.

- Group sizes: if the question or the data show groups of one size, does each of your groups have it?
- Order and naming: if samples, files or labels follow a pattern (for example, consecutive numbers per group), does your answer follow it? If it breaks the pattern, give the command output that forces the break.
- Counts and form: does the answer have the number of items, the units and the level of detail the question asks for?
- Where the data cannot separate two answers, choose the one that fits the design, and say that the design decided it.
"""


def protocol(evidence_checks: bool = False) -> str:
    """The protocol text that a solver gets, with the evidence checks if asked."""
    return f"{ANALYSIS_PROTOCOL}\n{EVIDENCE_CHECKS}" if evidence_checks else ANALYSIS_PROTOCOL


#: The task of a separate last call with `regularity_audit: true`: it gets the question
#: and the solver's answer, and checks only the answer against the question's structure.
REGULARITY_AUDIT = """\
You check one answer to the question above. Check only its fit to the structure of the question and the files.

1. List every regularity that the question and the files show: group sizes, the numbering and order of \
samples or files, naming patterns, and the count and form of answer the question asks for. Run commands \
to see them; do not rely on the solver's description.
2. For each regularity, say whether the answer keeps it.
3. For each regularity that the answer breaks, decide whether the data force the break. A break is forced \
only by a large effect that holds in every replicate and in a second method. A small difference in a \
summary score does not force it. If the break is not forced, change the answer so that it keeps the regularity.

End with the final answer in the form the question asks for, changed or not.
"""
