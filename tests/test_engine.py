import pytest

from episteme.experiment import run
from episteme.graph import KnowledgeGraph
from episteme.store import load


@pytest.fixture(scope="module")
def kg():
    return KnowledgeGraph(*load())


def test_chain_is_derived(kg):
    assert "integral_domain" in kg.derive("field", "commutative_ring")


def test_assumption_is_reported(kg):
    (assumed, _), = kg.derive("compact", "topological_space")["normal_space"]
    assert assumed == {"hausdorff"}


def test_context_supplies_assumption(kg):
    (assumed, _), = kg.derive("compact", "metric_space")["normal_space"]
    assert assumed == set()


def test_metric_facts_do_not_leak_into_topology(kg):
    assert "sequentially_compact" in kg.derive("compact", "metric_space")
    assert "sequentially_compact" not in kg.derive("compact", "topological_space")


def test_no_contradictions(kg):
    assert kg.contradictions() == []


def test_verified_only_excludes_unchecked_edges(kg):
    assert all(r.status.value == "unverified" for r in kg.relationships)
    assert kg.derive("field", "commutative_ring", verified_only=True) == {}


def test_no_circular_results(kg):
    assert "hausdorff" not in kg.derive("compact", "topological_space")


def test_naive_baseline_makes_errors(kg):
    result = run(kg)
    assert result["naive_false"] and not result["aware_false"]


def test_unknown_id_is_rejected(tmp_path):
    (tmp_path / "concepts.json").write_text("[]")
    (tmp_path / "contexts.json").write_text('{"x": {}}')
    (tmp_path / "relationships.json").write_text(
        '[{"source":"a","target":"b","type":"IMPLIES","explanation":"","reference":"","context":"x"}]')
    with pytest.raises(ValueError):
        load(tmp_path)
