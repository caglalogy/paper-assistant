- Record only what the abstract states. If a piece of information
  is missing, use null or an empty list. Do not guess.
- paper_type: "empirical" proposes a new method and tests it.
  "benchmark" compares existing methods or introduces a dataset.
  "survey" reviews the literature without experiments.
- task: the research topic of the paper in a few words, not the
  type of prediction problem.
- method_name: only a method the paper itself proposes. Methods
  that are only compared do not count.
- top_methods: include a method only if the abstract explicitly
  uses a superlative for it (strongest, best, most ...). Methods
  described as strong, useful or as alternatives are not included.
- datasets: only datasets mentioned by name. A count alone is not
  a dataset.