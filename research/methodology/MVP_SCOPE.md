# MVP Scope and Experiment Plan (v0.1, fixed at end of M01)

Goal of the MVP: **find out whether the instrument works.** High model scores
are not the goal (directive §23). Three families, each built narrow and deep.

## MVP-A — Hidden Rule Discovery (`hrd`)

- **World.** A small discrete state (objects with attributes) evolves under a
  hidden rule set drawn from a typed rule grammar (conditional transforms,
  counters, interactions). The system chooses experiments (set the initial
  state, apply an action), observes outcomes, then answers **environment-level
  queries** (predict the outcome of unseen configurations; WorldTest-style).
- **Difficulty parameters.** Number of rules, rule interaction depth, number
  of attributes, observation noise, and the minimum number of distinguishing
  experiments. The last one is computed exactly by hypothesis-elimination over
  the finite hypothesis space at generation time. That number is the
  instance certificate.
- **Verification.** Exact. The ground-truth rules are executed on query
  configurations.
- **References.** Random experimenter; heuristic (vary one attribute at a
  time); information-matched Bayesian eliminator (strong); oracle (knows the
  rules).
- **Splits.** Seed; skin (rename symbols and attributes); structure (unseen
  rule compositions); generator (an unseen rule *type* in the grammar).

## MVP-B — Structural Transfer (`xfer`)

- **Design.** The same latent structure (for example a group action or a
  finite automaton) is presented in two surface families (a symbolic sequence
  task and a grid-movement task). Learn in family 1, test in family 2.
- **Measures.** Learning gain against placebo (§3 of the protocol), and
  positive or negative transfer.
- **Key control.** Pure skin change against a genuinely different surface
  family. These are reported separately (directive U10).

## MVP-C — Algorithmic Discovery on generated ISAs (`isa`)

- **World.** A generated register/stack VM. Its instruction semantics come
  from a grammar, so it is not a public esolang and has zero corpus presence.
  The system may run programs in a sandboxed interpreter (Agent category) or
  not (Core), and must produce a program meeting a spec.
- **Verification.** Hidden tests plus exhaustive checks on small inputs.
  Quality is program length or step count against the best known solution. A
  superoptimiser gives exact optima for small instances. For larger ones the
  best-known value is labelled as a bound.
- **H9 check.** An adversarial invalid-candidate set must yield 0 false
  positives.

## Generator design requirements (from SIM-001/002)

- Each item draws a fresh hidden structure (RD-018).
- Step count n_min and compositional depth are separately controllable and
  sampled orthogonally (RD-019).

## Acceptance criteria per family (gate for M05 → M06)

1. Generator determinism: same (version, d, seed) gives a byte-identical
   instance (property test).
2. Every instance has a certificate. Unsolvable instances are rejected at
   generation and counted.
3. Discriminant validity: references ordered random < heuristic < search ≤
   strong, with non-overlapping 95% intervals (protocol §4).
4. Monotonicity of success in each declared parameter for reference agents
   (protocol §2.2).
5. Verifier soundness: 0 false positives on an adversarial set, and 0 false
   negatives on oracle solutions.
6. Private split material is never in Git. Commit-reveal hashes of private
   seeds are recorded.
7. Negative-control certificate (after ARC-AGI-3 §3.5). For each instance,
   an exact or bounded probability that the random policy succeeds within
   budget B. Non-tutorial difficulty levels require P_win(random) ≤ 1e-4,
   unless the family is explicitly a guessing-sensitive one.
8. Generator distinctness (after ARC-AGI-3 §3.4). A held-out generator G′
   counts as distinct from training-side generators G only if the shortest
   known reference solver for G ∪ G′ is not ≥ 50% shorter than the two
   separate solvers concatenated. "Shortest known" is the reference-solver
   source size after minification. This is a heuristic proxy; record it as
   such.

## First real-model experiment (M11, pre-registration draft)

- Systems: the open-weight models available on the local Ollama endpoint at
  run time (`ollama list`), recorded in run metadata. Category Core first, then Agent. Local and
  offline.
- **Primary outcome:** t\*₀.₈ per family per split level at 3 budgets.
- **Pre-registered predictions** (written before running):
  P1, gap(L-generator) > gap(L-skin) (H2);
  P2, learning gain > 0 with placebo ≈ 0 (H3);
  P3, budget elasticity > 0 at the low end (H6).
- Sample size: from the M08 pilot variance. It is not fixed now.
- Negative results are reported in `EXPERIMENT_REGISTRY.md` and in the paper.

## Explicitly out of MVP scope

U02 (artificial language), U03 (formal mathematics with Lean), U04
(strategy), U06 (causality; CausaLab already covers it, so reconsider only
with a distinct angle), U08, U09, U11, U12, the Collaborative and Frontier
categories, the web UI and the passport PDF. These are listed in
`OPEN_QUESTIONS.md` with the reason each was deferred.
