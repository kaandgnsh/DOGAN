# H2 design — generalisation gap across split levels (pre-registration draft)

Written 2026-11-29, **before** any H2 data exist.

## Question

Does a system's capacity on held-out *structures* fall below its capacity on
new *seeds* of seen structures, beyond what a pure *surface* change (skin)
explains? (HYPOTHESES.md H2.)

## Why reference agents cannot test H2

The search references have no experience to carry over. They provide a
**negative control** for incidental difficulty differences between groups.
Probe choices, tie-breaking and the mix of structures can still affect
observed success. EXP-025 and EXP-026 check different public development
partitions. The raw skin–structure difference varies across them and is
positive in the easier cell of EXP-026 even without experience.

## Protocol for LLMs (Adaptive category, in-context experience)

1. **Experience set.** k = 3 solved episodes of hrd items with structure
   signatures in the *train* split (`assign_split(signature, salt)`). Each
   shows the full transcript: the experiments, the observed outputs and the
   correct query answers. They are shown in the context before the test
   episode.
2. **Test conditions** at the same (A, V, R, D) cell and budget:
   - **seed:** new item, structure signature equal to one in the experience
     set (new random queries);
   - **skin:** `hrd_skin` of a seed-condition item (same structure, permuted
     attributes, rotated values);
   - **structure:** new item whose signature is in the *test* split
     (never seen).
3. **Controls:**
   - no-experience (k = 0) on the same test items;
   - placebo experience (k = 3 episodes from a different (R, D) cell).
4. **Outcome:** success; also per-query accuracy relative to the identity
   heuristic on the same items (RD-026).

## Estimands and decision rule

- gap_skin = rate(seed) − rate(skin) and gap_struct = rate(seed) −
  rate(structure). Both are paired by cell; CIs come from a cluster bootstrap
  over experience sets.
- Report raw gaps for k = 0 and k = 3. The primary contrast is the difference
  in experience gain, Δ = [P(skin, k=3) − P(skin, k=0)] −
  [P(structure, k=3) − P(structure, k=0)], with the same items under both
  experience conditions (RD-041).
- **Accept H2** if the 95% block-bootstrap CI for Δ lies entirely above zero.
  A CI lying entirely in [−0.1, +0.1] also rules out a difference of at least
  ten percentage points in either direction. Report uncertainty when the
  interval overlaps zero and extends beyond either equivalence boundary.
- **Experience validity:** rate(seed, k = 3) − rate(seed, k = 0) must be > 0.
  Otherwise there is no learning to generalise and H2 is untestable for that
  system (report "not identifiable").

## Sample size

From EXP-004, local small models are at the floor (≤ 0.1) at the tested
cells, so experience validity is likely to fail for them. Power will be set
from the first k = 0 vs k = 3 pilot (n = 30 per condition). H2 is only run
for systems that pass experience validity. EXP-027 specifies and implements
the prerequisite k = 0 vs k = 3 pilot on matching latent rules.

## Known threats

- **Context length:** 3 transcripts add about 3k tokens; record truncation.
- **Signature collisions:** two structures with the same signature are
  treated as the same structure; the signature definition is in
  `dogan.core.splits`.
- **Generator-level novelty is outside this design.** The `hrd-set` grammar
  and its skin transformation are available for a separate comparison.
  Generator distinctness still requires C8 evidence.
