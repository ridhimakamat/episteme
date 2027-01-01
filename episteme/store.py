"""Load the JSON files and reject bad records early."""
import json
from pathlib import Path

from .models import Concept, Relationship, RelationType, Status

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load(data_dir=DATA_DIR):
    """Return (concepts by id, list of relationships, contexts)."""
    def read(name):
        return json.loads((Path(data_dir) / name).read_text(encoding="utf-8"))

    concepts = {}
    for record in read("concepts.json"):
        concept = Concept(**record)
        if concept.id in concepts:
            raise ValueError(f"duplicate concept id: {concept.id}")
        concepts[concept.id] = concept

    contexts = read("contexts.json")
    relationships = []
    for record in read("relationships.json"):
        record["type"] = RelationType(record["type"])
        record["status"] = Status(record.get("status", "unverified"))
        record["assumptions"] = tuple(record.get("assumptions", ()))
        rel = Relationship(**record)
        for cid in (rel.source, rel.target, *rel.assumptions):
            if cid not in concepts:
                raise ValueError(f"unknown concept id: {cid}")
        if rel.context not in contexts:
            raise ValueError(f"unknown context: {rel.context}")
        relationships.append(rel)
    return concepts, relationships, contexts
