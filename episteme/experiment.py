"""Experiment 1: how often does naive transitivity produce false statements?

Baseline: pool every implication, ignoring context and assumptions.
Test set: the recorded counterexamples (statements known to be false).
"""
import networkx as nx

from .models import RelationType


def naive_graph(kg):
    g = nx.DiGraph()
    g.add_nodes_from(kg.concepts)
    for r in kg.relationships:
        if r.type in (RelationType.IMPLIES, RelationType.EQUIVALENT_TO):
            g.add_edge(r.source, r.target)
        if r.type == RelationType.EQUIVALENT_TO:
            g.add_edge(r.target, r.source)
    return g


def run(kg):
    negatives = [r for r in kg.relationships if r.type == RelationType.DOES_NOT_IMPLY]
    g = naive_graph(kg)
    naive = [r for r in negatives if nx.has_path(g, r.source, r.target)]
    aware = {r for r, _ in kg.contradictions()}
    return {"negatives": len(negatives), "naive_false": naive, "aware_false": list(aware)}
