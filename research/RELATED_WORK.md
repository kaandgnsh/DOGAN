# Related Work (draft for paper §4)

*Draft prose. Citation keys refer to `research/references.bib`. Claims about
paper internals are abstract-level until the matrix row says `full-text`.*

**Formal definitions of intelligence.** Legg and Hutter define universal
intelligence as an agent's expected performance over all computable
environments, weighted by their Kolmogorov complexity [legg2007universal],
building on Solomonoff induction [solomonoff1964formal] and AIXI
[hutter2005uai]. The definition is incomputable. Leike and Hutter further show
that it depends on the choice of reference machine, with no invariance theorem
[leike2015bad]. Hibbard proves bias and No-Free-Lunch results for finite
variants [hibbard2009bias], consistent with the general NFL theorem
[wolpert1997nfl]. We take from this line that a machine-intelligence score is
always relative to a declared environment distribution. DOGAN makes that
distribution explicit instead of claiming universality.

**Practical, human-free tests.** Hernández-Orallo's C-test
[hernandez2000beyond] and the anytime intelligence test with Dowe
[hernandez2010anytime] already proposed generated environments of adaptive
complexity, with no human judges. The broader programme argues for
ability-oriented rather than task-oriented evaluation [hernandez2017abilities,
hernandez2017measure, hernandez2020twenty]. DOGAN belongs to this tradition.
Its intended additions are solver-certified instances, resource conditioning,
and an empirical validity programme for modern LLM agents.

**Skill-acquisition efficiency and ARC.** Chollet defines intelligence as
skill-acquisition efficiency relative to priors and experience
[chollet2019measure]. The ARC benchmarks operationalise this with
human-solvable novel tasks [arc2024report, arc2025agi2]. ARC-AGI-3 moves to
interactive environments without instructions and scores action efficiency
against human baselines [arc2026agi3]. DOGAN shares the focus on novelty and
efficiency but does not use human calibration to scale difficulty.

**Capability frontiers and profiles.** METR measures the human-time length of
tasks that agents complete with 50% reliability [kwa2025metr], and notes
sensitivity to modelling assumptions [metr2026sensitivity]. General-scales
work (ADeLe) annotates instance demands on 18 rubric scales and predicts
instance-level success [zhou2025adele]. Measurement layouts infer capabilities
from instance features with Bayesian models [burden2023triangulation].
Factor analyses find low-rank structure in LLM benchmark results
[burnell2023structure, ruan2024observational]. DOGAN's frontier has the same
mathematical form as METR's horizon and as IRT thresholds [martinez2019irt,
polo2024tiny, zhuang2023cat]. Its difficulty axis is structural and certified.
Whether that axis predicts better than rubric demands is an empirical question
we test.

**Procedural and dynamic benchmarks.** Procedural generation for
generalisation was established in RL [cobbe2019procgen, kirk2021zsg] and in
games research [togelius2011pcg, summerville2017pcgml, perez2018gvgai,
genesereth2005ggp, piette2019ludii]. For LLMs, dynamic and generated
benchmarks control complexity [zhu2023dyval, fan2023nphard] or provide
generators with verifiers [stojanovski2025rg]. Controlled complexity sweeps
reveal sharp failure points [dziri2023faith, shojaee2025illusion]. Interactive
world-model and causal-discovery benchmarks probe learned models
[warrier2025worldtest, causalab2026, acedbench2026, cdbench2026]. Esoteric- and
novel-language benchmarks probe program synthesis outside the training
distribution [esolang2026, pylang2026].

**Measurement quality.** Construct validity theory [cronbach1955construct,
messick1995validity] has been applied to AI benchmarks [raji2021everything,
bean2025constructs]. Statistical practice for evals stresses clustered errors
[miller2024errorbars], the failure of CLT intervals at small n
[bowyer2025clt], instance-level reporting [burnell2023rethink] and, for
adaptive designs, anytime-valid confidence sequences [howard2021cs,
waudby2020betting]. Equating theory [kolen2014equating] informs comparisons
across benchmark versions.

**Contamination, saturation and gaming.** Contamination is documented and
partially detectable [sainz2023trouble, oren2023proving, golchin2023timetravel,
zhang2024gsm1k]. Fresh-instance and dynamic benchmarks mitigate it
[white2024livebench, jain2024livecodebench, kiela2021dynabench]. Benchmarks
saturate quickly [ott2022saturation]. Very hard static sets delay saturation
[phan2025hle, glazer2024frontiermath]. Goodhart effects and reward hacking
[manheim2018goodhart, skalse2022rewardhacking, amodei2016concrete] move the
threat from instance leakage to generator overfitting.

**Agents, cost and discovery.** Agent benchmarks [liu2023agentbench,
jimenez2023swebench, paglieri2024balrog] and holistic suites [liang2022helm,
srivastava2022bigbench, chiang2024arena] dominate current practice. Kapoor et
al. argue for cost-aware Pareto evaluation [kapoor2024agents]. Verifiable
discovery succeeds where machine-checkable evaluators exist
[romera2024funsearch, novikov2025alphaevolve, trinh2024alphageometry,
silver2018alphazero], including formal proof [moura2021lean4,
zheng2021minif2f, tsoukalas2024putnambench]. It is weaker where judgement is
textual [lu2024aiscientist].
