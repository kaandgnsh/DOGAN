# Why human-independent evaluation is needed: motivating cases

Every case cites a source verified by `scripts/verify_sources.py`. Every
factual claim below is taken from that source's registry abstract unless
marked otherwise. Each case ends with the lesson DOGAN draws from it, and the
section after the positive cases lists the counter-cases that limit what
these examples prove.

## A. A result can be valid even when no human can check it in full

**A1 — Formally verified proofs.**
- The Kepler conjecture on dense sphere packings has a complete formal proof
  in the HOL Light and Isabelle proof assistants: the Flyspeck project
  (`hales2017kepler`).
- The Four Colour Theorem has a formal proof as well (`gonthier2008fourcolour`).

In both cases, correctness rests on a small trusted proof checker rather
than on a human reading every step.

**A2 — Machine proofs far too large for any human to read.**
- *Schur Number Five* (S(5) = 160) was solved by massively parallel SAT
  solving. The validated proof is **two petabytes** in size
  (`heule2017schur`).
- The *Boolean Pythagorean Triples* problem, a decades-old open problem in
  Ramsey theory, was solved by cube-and-conquer SAT and verified
  (`heule2016pythagorean`).
- *Keller's conjecture* in dimension 7 was resolved by SAT solving with
  symmetry breaking (`brakensiek2020keller`).

**A3 — The founder's thought experiment.** Suppose an AI produces a proof of
the Riemann Hypothesis that no human can follow, but that a trusted formal
system (for example Lean) checks. Then the result's validity does not depend
on human comprehension. A1–A2 show that this situation already exists for
real theorems at smaller scale. *This is a hypothetical. No such proof
exists.*

> **Lesson for DOGAN.** Success is decided by verifiers (proof checkers,
> exhaustive execution, certificates), never by human judgement of the
> solution. This is DOGAN's "objective verification" law. The trusted base
> is still explicit: the checker's kernel and the correctness of the
> *formal statement* (a mis-formalised theorem can be proved "correctly").
> Both are listed as threats in Frontier evaluation (directive §16).

## B. Human play and human data are not a ceiling

**B1 — Go without human knowledge.** *Mastering the game of Go without
human knowledge* (`silver2017alphagozero`) learned Go from self-play only.
The predecessor that learned from human games (`silver2016alphago`) is
described in a separate paper.

**B2 — The founder's chess example: AlphaZero.** One self-play algorithm
taught itself chess, shogi and Go. In the paper's own summary it
"managed to beat state-of-the-art programs specializing in these three
games" (`silver2018alphazero`). The match conditions of the 2017–2018 chess
matches against Stockfish were debated afterwards. *That debate is not
reviewed here.* The defensible point is narrower: strong play was reached
without learning from human games.

> **Lesson.** A human performance level is at most one reference point on a
> scale. If DOGAN capped or normalised by human performance, as ARC-AGI-3
> does with its 1.15× human-efficiency cap (`arc2026agi3`, full text), it
> could not express such results. **And one superhuman skill does not prove
> general intelligence.** AlphaZero is a single-domain-class system, so DOGAN
> reports per-family profiles, never a single "superhuman" label.

## C. Machines discover algorithms and constructions humans had not found

- **AlphaTensor** (`fawzi2022alphatensor`) found matrix-multiplication
  algorithms that beat the state of the art for many sizes. For 4×4
  matrices over a finite field it improves on Strassen's two-level algorithm
  "for the first time … since its discovery 50 years ago".
- **AlphaDev** (`mankowitz2023alphadev`) discovered small sorting routines
  that outperformed previously known human benchmarks. They were integrated
  into the LLVM standard C++ sort library.
- **FunSearch** (`romera2024funsearch`) paired an LLM with a systematic
  evaluator and found new cap-set constructions beyond the best known, in
  finite dimensions and asymptotically.

> **Lesson.** In each case the *evaluator* (correctness and cost checks,
> known bounds) made the discovery trustworthy. DOGAN's MVP-C (`isa`) and
> its Frontier programme follow the same design: evaluator first. The
> AI Scientist line (`lu2024aiscientist`) shows the opposite failure, where
> quality is judged by text.

## D. Science judged against the world, not against people

**AlphaFold** (`jumper2021alphafold`) was validated in the blind CASP14
assessment and was competitive with experimental structures in a majority
of cases.

> **Lesson.** Some verification is *physical or experimental*. DOGAN's
> scientific-discovery family (U11) must score predictions against hidden
> ground truth, not against expert opinion.

## E. Counter-cases: why one "superhuman" number is misleading

**E1 — Superhuman yet exploitable.** Adversarial policies beat KataGo
running at superhuman settings with a > 97% win rate, by tricking it into
blunders, not by playing well (`wang2023adversarialgo`). The attack is
simple enough that human experts can execute it unaided.
**Lesson:** strength and robustness are different axes. DOGAN reports
robustness separately and never folds it into a capability score.

**E2 — Narrow superhumanity coexists with failure on novelty.** On
ARC-AGI-3's interactive environments, frontier systems scored below 1% at
launch, while every environment was solved by at least two of ten untrained
humans (`arc2026agi3`, full text).
**Lesson:** capability on one family does not transfer automatically. This
is why DOGAN measures generalisation across held-out *generators*.

**E3 — Human baselines are themselves unstable.** METR found that contractor
and maintainer completion times for the same tasks differ by 5–18×
(`kwa2025metr`, full text §4). A human-referenced difficulty scale depends on
*which* humans are timed. **Lesson:** this is one more reason DOGAN derives
difficulty from task structure, calibrated on reference agents.

## Summary

These cases support DOGAN's three design laws:
1. verification-based scoring;
2. no human ceiling or normaliser;
3. per-family, multi-axis profiles instead of one number.

They do **not** show that DOGAN measures general intelligence. That remains
the open empirical question H7.
