"""Data model: what a concept and a relationship are."""
from dataclasses import dataclass
from enum import Enum


class RelationType(str, Enum):
    DEFINES = "DEFINES"                # source is needed to define target
    IMPLIES = "IMPLIES"                # every object with property source has property target
    EQUIVALENT_TO = "EQUIVALENT_TO"    # implication in both directions
    GENERALIZES = "GENERALIZES"        # structure source includes structure target
    DOES_NOT_IMPLY = "DOES_NOT_IMPLY"  # there is a counterexample
    RELATED_TO = "RELATED_TO"          # informal link; never used for deduction


class Status(str, Enum):
    UNVERIFIED = "unverified"                # written down, not yet checked
    SOURCE_CHECKED = "source_checked"        # a human found it in the cited source
    FORMALLY_VERIFIED = "formally_verified"  # checked by a proof assistant (Lean)


@dataclass(frozen=True)
class Concept:
    id: str
    name: str
    definition: str
    domain: str
    source: str
    kind: str = "property"  # "property" or "structure"


@dataclass(frozen=True)
class Relationship:
    source: str
    target: str
    type: RelationType
    explanation: str
    reference: str
    context: str                   # kind of object the statement is about
    assumptions: tuple = ()        # extra hypotheses needed
    status: Status = Status.UNVERIFIED
