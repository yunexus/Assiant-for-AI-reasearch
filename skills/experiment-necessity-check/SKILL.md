---
name: experiment-necessity-check
description: Stops defensive, unnecessary experiments. Before adding any supplementary experiment, ablation, or extra dataset, checks whether it supplies new scientific evidence for the paper's core claims or only re-proves an existing conclusion, compares against representative top papers in the field, and gives a do / don't-do verdict. Use when the user (or another skill, a reviewer simulation, or a plan) proposes more experiments, asks "should we add X?", "is this experiment necessary?", or worries that reviewers might question the evidence.
---

# Experiment Necessity Check

Principle: **experiments serve the scientific question, not questions reviewers have not yet asked.** More experiments do not automatically make a paper more rigorous. Do not confuse "what else could we run" with "what do we still need".

## When triggered

Pause all supplementary experiments first. Do not start, plan in detail, or expand any experiment until this check is done.

## Steps

1. **Restate the core claims.** List the paper's main claims (usually 1–3) in one sentence each, from the user's draft, plan, or results. If they are unclear, ask before going further.

2. **Classify each proposed experiment.** For every candidate experiment, state:
   - Which core claim it relates to.
   - Whether it provides **new scientific evidence** (tests something not yet supported, rules out a real competing explanation, or tests a condition the claim depends on), or **repeats proof** of a conclusion that is already supported.
   - Its motivation: a scientific gap, or a defensive "reviewers might ask" / "the evidence is not comprehensive enough".

3. **Check the field's standard.** Search for representative high-quality papers in this specific field and venue tier (real, verifiable papers only; give title, venue, year). For each, name the comparable experiment and the purpose it served. Decide whether this kind of experiment is part of the **necessary evidence chain** in the field, or an optional extra.

4. **Apply the decision rule.** If the core conclusion still holds without the experiment, **do not run it** just to look complete or to enlarge the experimental section.

5. **Finish the main-line argument first.** Before any optional experiment, make sure the argument for each core claim is complete with the necessary evidence.

## Output

| Proposed experiment | Core claim it serves | New evidence or repeated proof | Field precedent (paper → purpose) | Necessary? | Verdict |
|---|---|---|---|---|---|

Then give:
- **Run**: the experiments that are necessary, with a one-line reason each.
- **Skip**: the ones that are not, with a one-line reason each, and, where useful, a sentence the user can put in the paper or rebuttal instead (e.g. a scope or limitation statement).
- **Missing**: any necessary evidence for a core claim that nobody proposed.

## Guardrails

- Do not cite papers you have not verified exist; if search is unavailable, say so and mark the field comparison as unverified.
- Do not drop experiments that a core claim genuinely depends on (e.g. a fair baseline, a held-out/external test, patient-level splitting in medical data); this check removes defensive extras, not required evidence.
- If a reviewer has actually raised a concern, treat it as a real question and evaluate it with the same rule, rather than refusing it.
