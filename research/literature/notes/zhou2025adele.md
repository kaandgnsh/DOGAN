# Reading notes — General Scales / ADeLe (`zhou2025adele`, arXiv 2503.06378v2)

Review depth: **full-text, targeted sections**: abstract, §2.1, §2.2, §3.4
and §4 (Discussion, including limitations), read 2026-11-28. Not read: §3.1–3.3
results, §6 Methods, appendices. Rubrics (appendix 10) were not read.

## Facts relevant to DOGAN

- **Scales (§2.1).** There are 18 demand dimensions on 0–5+ levels plus one
  non-demand dimension: 11 "primordial" capabilities, 5 knowledge,
  2 extraneous (Atypicality, Volume) and Unguessability (0–100). Rubric
  levels have three anchor instances each. Annotation is done by GPT-4o, with
  human agreement rWG ≈ 0.86 on average (§2.1).
- **Human references inside the scale.** The rubrics descend from a
  human-psychology taxonomy. **Volume is defined as proportional to the log of
  the time a fully competent human needs** (Table 1). The scales are therefore
  *anchored in human judgement and human time*, though not normalised by
  human success rates.
- **Ability definition (§2.2).** Bin instances by level on one dimension,
  keeping only instances where that dimension dominates. Fit a logistic curve
  of success against level. **Ability = the level at which success
  probability = 0.5.** The paper stresses that this is (a) *non-populational*,
  estimated from one system's data only and so stable when new systems are
  added, (b) on an absolute scale, (c) invariant to the task distribution,
  unlike accuracy, and (d) extendable to levels 6–10 for future systems
  without changing old estimates. It cites IRT and **LLTM** as the
  inspiration.
- **Amalgamation (§2.1).** Composing many simple items ("collages") raises
  difficulty through error accumulation without raising cognitive demand.
  This *underestimates* capability. ADeLe models it as an extraneous
  dimension (Volume).
- **Predictive validity (§3.4).** Instance-level success is predicted by a
  random forest on the 19 demand values. It is compared with an RF on GloVe
  embeddings and with a fine-tuned LLaMA-3.1-8B. The data cover 15 LLMs, 63
  tasks and 16,108 instances.
  - Weighted AUROC: in-distribution 0.839, task-OOD 0.810, benchmark-OOD
    0.747 (Tables 3–5).
  - ECE: 0.011, 0.022 and 0.037 respectively.
  - In benchmark-OOD the demand assessor beats both baselines, with the
    largest drops for reasoning models.
  - Average accuracy as a predictor gives AUROC 0.5 at instance level.
- **Stated limitations (§4).** Few level-5+ items. Text modality only. Demand
  coverage gaps explain the OOD decline. Annotation and grading quality cap
  the predictive power.

## Consequences for DOGAN (important)

1. **DOGAN's capacity frontier is ADeLe's "ability" with a different x-axis.**
   Logistic curve, threshold crossing, non-populational, absolute,
   extensible: all of this already exists. The open-endedness argument (add
   higher levels without disturbing old estimates) is also already made.
   DOGAN must not claim any of these properties as new. `NOVELTY_ANALYSIS.md`
   C1 has been rewritten (2026-11-28).
2. **What remains different and testable.**
   (a) DOGAN's x-axis is *computed exactly from the generator*, not annotated
   by an LLM from a human-written rubric anchored in human judgement and human
   time.
   (b) DOGAN items are interactive and generated, so the demand of a new item
   is known before anyone runs it, with no annotation noise.
   (c) DOGAN items carry solver certificates.
   Whether (a)–(c) give *better* prediction or only *cleaner* measurement is
   exactly the M12 head-to-head question. ADeLe's own explanation of its OOD
   decline is demand-coverage gaps, which generators can fill by design.
   That is a concrete, plausible advantage to test, not to assume.
3. **Adopt their evaluation metrics** for H7 so that results are directly
   comparable: instance-level AUROC and ECE (plus log-loss), with task-OOD and
   benchmark-OOD (for DOGAN, generator-OOD) holdouts. Baselines: average
   accuracy (AUROC 0.5 by construction), embedding RF, and the ADeLe demand
   vector applied to DOGAN items as text.
4. **Amalgamation null model.** If a structural parameter only adds more
   independent steps, success follows P ≈ (1 − ε)^n, where ε is a per-step
   error rate. DOGAN must fit this **per-step reliability null** and show that
   its structural parameters (rule interaction depth, distinguishing-experiment
   count) explain success *beyond* it. Otherwise the "frontier" is a
   reliability measure, not a capability measure. Added to the protocol (§2.3)
   and to H4.
5. Their non-populational argument also answers part of F4: per-system
   frontiers do not need many systems. Only *cross-system* claims (H1, H5,
   H7-across-models) do.
