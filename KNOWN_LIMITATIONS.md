# Known Limitations

1. The literature review is mostly abstract-level (see `PRIOR_ART_MATRIX.csv`,
   `review_depth`). Statements about paper internals are provisional.
2. Searches for prior art used one web search engine and the arXiv/Crossref
   registries. "Not found" is not proof of novelty.
3. DOGAN cannot prove the absence of contamination for closed-weight models.
   Generated instances reduce instance leakage, not generator leakage.
4. All scores are relative to the declared generator families (RD-001).
5. Population-level claims (factor structure, cross-model prediction) are
   infeasible on current resources (F4).
6. No independent human reviewer has assessed any part yet. The reviewer
   sections in the milestone reports are AI self-critique and do not
   replace independent review (directive §34).
