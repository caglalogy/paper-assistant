# Labeling Guide

Rules for writing the expected record for a paper abstract.
When a new abstract raises a question these rules do not answer,
make a decision, add it here, and log it at the bottom.

## General principles

- Record only what the abstract states. Do not add anything you
  know about the paper from elsewhere.
- If the abstract does not give a piece of information, leave the
  field empty (`null` or an empty list). Do not guess.

## Field rules

### paper_type

- `empirical`: proposes a new method and tests it with experiments.
- `benchmark`: compares existing methods, or introduces a dataset
  or benchmark. 
- `survey`: reviews the literature without running experiments.
- `theory`, `position`, `not_ml`: theoretical work, opinion piece,
  not a machine learning paper.

Example: "We compared 12 methods for interpreting RFs" -> `benchmark`

### method_name

Only the method the paper itself proposes. Methods that are merely
compared do not go here.

Counter-example: SLIM and inTrees are compared methods, not proposed
ones, so `method_name` stays `null`.

### top_methods

A method goes on the list only if the abstract explicitly uses a
superlative for it (strongest, best, most compact, most closely).
`scope` says what it was best at.

- Example: "SLIM provided the strongest general performance"
  -> included, scope: regression
- Example: "ART consistently produced the most compact
  representations" -> included
- Counter-example: "NH and SIRUS offered strong structural
  similarity" -> not included ("strong", not "strongest")
- Counter-example: "CTree and OC-CART providing useful
  alternatives" -> not included

### datasets

Only datasets mentioned by name. A count alone is not enough.

Counter-example: "67 benchmark datasets" -> empty list

### task, results, code_available

No special rules yet. Add them when an abstract forces a decision.

## Decision log

- 2026-11-28, random forest interpretation abstract: the correct
  answer to "which method is the best?" is "none". The abstract
  says no method performed best across all objectives.
- 2026-11-28, same abstract: added the `top_methods` field, because
  the most useful information in a comparison paper (which method
  won where) had no place in the schema.

## Open questions

Found while reading the NViT abstract (vit_pruning), 2026-11-30.
To be decided in Phase 3, after looking at 10-15 abstracts together.

- Baseline is lost. The abstract reports results against three
  different baselines (DeiT-Base, DeiT Small/Tiny, SWIN-Small), but
  `Result` has no field for "compared to what". Two rows end up as
  "parameter reduction 5.1" and "parameter reduction 3.3" on the
  same dataset and look contradictory. Add a `baseline` field?

- Units are mixed. `value: 2.6` means "2.6x" and `value: 1` means
  "1%". Both sit in the same field with no unit. Add a `unit` field,
  or split into separate fields?

- Bounds are lost. "more than 1% accuracy gain" became `value: 1`.
  Do we need a way to record "at least" and "at most"?

- top_methods and "outperforms prior art". The abstract says "These
  results outperform prior art by a large margin" but uses no
  superlative. Under the current rule NViT is not included. Should a
  claim of beating prior work or being state of the art count?