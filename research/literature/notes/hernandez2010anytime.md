# Reading notes — Hernández-Orallo & Dowe 2010, "Measuring universal intelligence: Towards an anytime intelligence test" (`hernandez2010anytime`)

Artificial Intelligence 174 (2010) 1508–1539. Review depth: **full-text
(targeted)**. Read: abstract, §4 (all subsections), §5.2, §7, §8, and the
search for any empirical part. The PDF is in `research/literature/private/`
(gitignored, never published).

## What the paper proposes

- Makes Legg–Hutter universal intelligence practical:
  - a finite sample of environments;
  - Levin's computable Kt^max instead of K;
  - finite interactions;
  - rewards averaged rather than accumulated;
  - time included (§7.1).
- **Item difficulty is set a priori, not from examinee data:** "In our case,
  however, the difficulty of each item is determined theoretically and not
  experimentally" (§5.2). It explicitly contrasts this with CAT/IRT, which
  calibrate on past examinee populations.
- **An adaptive, anytime test** (§5.2, Algorithm 1): complexity ξ and time
  slot τ start low and are raised or lowered according to performance. The
  test can be stopped at any time; more time gives a better estimate.
- **Discriminative environments:**
  - *reward-sensitive* (Definition 7: the agent's actions can always change
    future rewards; no dead ends);
  - *balanced* (a random agent scores 0 in the limit; rewards in [−1, 1]).
- **Score aggregation is hard** (§4.4): performance versus complexity is a
  curve "difficult to summarise in a single number" (Fig. 4).
- **Speed vs intelligence** (§7.2): run a time-sensitive and a
  time-insensitive version and report a pair (potential intelligence,
  speed) instead of one value.
- **K and intuitive difficulty diverge** (§4.1, Example 3): high-K
  environments can be easy, because complex parts may be practically
  unreachable or rarely relevant.
- **No empirical results.** The paper is theoretical. Implementation and
  experimentation are listed as the top future work (§8). §6 gives example
  environment classes only.

## Mapping to DOGAN (what is prior art, what differs)

| DOGAN element | This paper | Status for DOGAN's novelty claims |
|---|---|---|
| Difficulty from task structure, not from human/examinee data (C1 core idea) | **yes**: a priori Kt^max complexity, explicitly not experimental | **prior art for the principle.** DOGAN must not claim it |
| Adaptive difficulty, frontier over complexity | yes (adaptive anytime test; score as a curve over complexity) | prior art |
| Negative control: random agent at 0 | yes (balanced environments) | prior art; DOGAN's executable P_win ≤ 1e-4 bound is a concrete operationalisation |
| No dead parts of a task | yes ("no dead code"; reward-sensitive) | prior art; DOGAN's "no removable rule subset" check is an exact implementation for hrd |
| Separate speed/budget from ability | yes ((potential intelligence, speed) pair) | prior art for the idea; DOGAN's budget-conditioned frontier d\*(B) is a different estimand (C3 narrows) |
| **Difficulty measure** | Kt^max of the environment program (universal, but they note it is not intuitive difficulty) | **differs:** DOGAN uses declared structural features, certified per item, with weights calibrated on reference agents and an amalgamation null. The authors argue that description-length notions "would not work" for their universal aim; DOGAN gives up universality on purpose (RD-001) |
| **Empirical validation** | none | **DOGAN's main difference:** discriminant gates, simulation studies of estimator and intervals, acceptance checks, real model runs, reproducibility |
| LLM / modern agent evaluation | none (2010) | differs |

## Consequences

1. NOVELTY_ANALYSIS C1 is narrowed again (RD-038). DOGAN's candidate
   contribution is not "a priori structural difficulty" (this paper, 2010)
   but **its operationalisation and empirical validation for modern AI
   systems**: certified generators, reference-agent calibration, executable
   validity gates, calibrated frontier intervals, and the predictive test H7.
2. The paper's warning that K-type complexity ≠ experienced difficulty
   (Example 3) matches DOGAN's empirical findings: hrd depth D does not
   matter to search (EXP-003), and isa difficulty follows the certified
   optimum, not the planted length (EXP-007). DOGAN tests this question
   empirically; this paper leaves it theoretical.
3. Cite prominently in Related Work as the closest conceptual ancestor
   (already the case), now with full-text-level claims.
