"""Knowledge graph and context-aware deduction."""
from collections import deque

import networkx as nx

from .models import RelationType, Status


class KnowledgeGraph:
    def __init__(self, concepts, relationships, contexts):
        self.concepts = concepts
        self.relationships = relationships
        self.contexts = contexts
        self.graph = nx.MultiDiGraph()
        self.graph.add_nodes_from(concepts)
        for rel in relationships:
            self.graph.add_edge(rel.source, rel.target, rel=rel)

    def neighbors(self, cid):
        """All relationships touching a concept."""
        return [r for r in self.relationships if cid in (r.source, r.target)]

    def path(self, a, b):
        """Shortest chain of links, ignoring direction. A lead to explore, NOT a proof."""
        try:
            return nx.shortest_path(self.graph.to_undirected(as_view=True), a, b)
        except nx.NetworkXNoPath:
            return None

    def cross_domain(self):
        c = self.concepts
        return [r for r in self.relationships if c[r.source].domain != c[r.target].domain]

    def _scope(self, context):
        """A context plus everything it inherits from, and the facts that always hold there."""
        seen, facts, todo = set(), set(), [context]
        while todo:
            name = todo.pop()
            if name not in seen:
                seen.add(name)
                todo += self.contexts[name].get("parents", [])
                facts |= set(self.contexts[name].get("facts", []))
        return seen, facts

    def _implication_edges(self, context, verified_only):
        scope, facts = self._scope(context)
        edges = {}
        for r in self.relationships:
            if r.context not in scope or (verified_only and r.status == Status.UNVERIFIED):
                continue
            needed = frozenset(r.assumptions) - facts
            if r.type in (RelationType.IMPLIES, RelationType.EQUIVALENT_TO):
                edges.setdefault(r.source, []).append((r.target, needed, r))
            if r.type == RelationType.EQUIVALENT_TO:
                edges.setdefault(r.target, []).append((r.source, needed, r))
        return edges

    def derive(self, start, context, verified_only=False):
        """Everything `start` implies in `context`.

        Returns {concept: [(assumptions, proof_steps), ...]}. Only proofs whose
        assumption sets are minimal are kept.
        """
        edges = self._implication_edges(context, verified_only)
        found = {start: [(frozenset(), ())]}
        queue = deque([(start, frozenset(), ())])
        while queue:
            node, assumed, proof = queue.popleft()
            for target, needed, rel in edges.get(node, []):
                total = assumed | needed
                known = found.setdefault(target, [])
                if any(old <= total for old, _ in known):
                    continue
                known[:] = [(old, p) for old, p in known if not total < old]
                step = proof + ((node, target, rel),)
                known.append((total, step))
                queue.append((target, total, step))
        del found[start]
        # "X, assuming X" is circular, so drop proofs that assume their own conclusion.
        found = {k: [(a, s) for a, s in v if k not in a] for k, v in found.items()}
        return {k: v for k, v in found.items() if v}

    def contradictions(self):
        """Derived implications that a recorded counterexample says are false."""
        bad = []
        for r in self.relationships:
            if r.type != RelationType.DOES_NOT_IMPLY:
                continue
            _, facts = self._scope(r.context)
            allowed = set(r.assumptions) | facts
            for assumed, proof in self.derive(r.source, r.context).get(r.target, []):
                if assumed <= allowed:
                    bad.append((r, proof))
        return bad
