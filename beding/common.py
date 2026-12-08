"""Shared types for Beding."""
from __future__ import annotations

from dataclasses import dataclass

CLAUSE_TYPES = ["Change of Control", "Anti-Assignment", "Exclusivity", "Non-Compete"]


@dataclass(frozen=True)
class Contract:
    id: str
    text: str


@dataclass(frozen=True)
class Span:
    start: int
    end: int


@dataclass(frozen=True)
class Finding:
    contract_id: str
    clause_type: str
    quote: str
    start: int | None
    end: int | None
    verified: bool
