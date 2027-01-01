# Episteme

A small research prototype: can a knowledge graph of mathematics say what follows from what
without producing false statements?

## Run it (Python 3.10+)

    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    pytest -q
    python -m episteme stats
    python -m episteme show compact
    python -m episteme derive compact topological_space
    python -m episteme derive compact metric_space
    python -m episteme path noetherian unitary
    python -m episteme cross
    python -m episteme check
    python -m episteme experiment

## How the code fits together (read in this order)

1. `episteme/models.py`: a concept and a relationship.
2. `data/*.json`: the knowledge itself.
3. `episteme/store.py`: loading and validation.
4. `episteme/graph.py`: `derive` is a breadth-first search that also collects the
   assumptions used along the way.
5. `episteme/experiment.py`: the first measurement.

## The key idea

"A implies B" is only true in a setting. Compact implies sequentially compact in metric
spaces, but not in all topological spaces. So every edge carries a `context` and optional
`assumptions`, and deduction respects both.

## Experiment 1

Test set: 23 recorded false implications. Ignoring context and assumptions, transitive
closure derives 5 of them; context-aware deduction derives 0.

Limits: the graph is tiny and hand-built, and the same author wrote the edges and the
counterexamples. The 0/23 is a consistency check, not evidence of general accuracy.

## Status of the data

All records are `unverified`. They were drafted by an AI assistant, and the cited books have
not been checked against them. References name a book, not a theorem or page number.
Mark a record `source_checked` only after finding the statement in the book yourself.

## Not built yet

Semantic retrieval, LLM suggestions, Lean verification, Streamlit interface.
