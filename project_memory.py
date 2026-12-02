"""Deterministic, evidence-carrying memory. No language model or text extraction."""
from dataclasses import asdict, dataclass
from datetime import date
import json
from pathlib import Path


def day(value):
    if not isinstance(value, str):
        raise ValueError('Dates must be ISO YYYY-MM-DD strings')
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError('Dates must be ISO YYYY-MM-DD strings') from exc
    if parsed.isoformat() != value:
        raise ValueError('Dates must be ISO YYYY-MM-DD strings')
    return value


@dataclass(frozen=True)
class Claim:
    id: str
    subject: str
    key: str
    value: str
    valid_from: str
    valid_to: str | None
    recorded_on: str
    source: str
    corrects: str | None = None

    def __post_init__(self):
        for name in ('id', 'subject', 'key', 'value', 'source'):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f'{name} must be nonempty text')
        day(self.valid_from)
        day(self.recorded_on)
        if self.valid_to is not None and day(self.valid_to) <= self.valid_from:
            raise ValueError('valid_to must be after valid_from (exclusive end)')
        if self.corrects is not None and (
            not isinstance(self.corrects, str) or not self.corrects.strip()
        ):
            raise ValueError('corrects must be a claim ID or null')


class Notebook:
    """Append-only in-memory collection; supplied records are immutable.

    Corrections replace the entire interval of a specific claim, not every
    disagreeing claim. Date intervals are [valid_from, valid_to). Knowledge
    cutoffs include records recorded on that date. Dates have day precision.
    """
    def __init__(self, claims=()):
        self._claims = []
        self._by_id = {}
        for claim in claims:
            self.add(claim)

    @property
    def claims(self):
        return tuple(self._claims)

    def add(self, claim):
        if not isinstance(claim, Claim):
            raise ValueError('Expected a validated Claim')
        if claim.id in self._by_id:
            raise ValueError('Duplicate claim ID')
        if self._claims and claim.recorded_on < self._claims[-1].recorded_on:
            raise ValueError('Append records in knowledge-date order')
        if claim.corrects is not None:
            previous = self._by_id.get(claim.corrects)
            if previous is None:
                raise ValueError('Correction must reference an earlier record')
            fields = ('subject', 'key', 'valid_from', 'valid_to')
            if any(getattr(claim, f) != getattr(previous, f) for f in fields):
                raise ValueError('Correction must match subject, key and full interval')
        self._claims.append(claim)
        self._by_id[claim.id] = claim

    @classmethod
    def load(cls, path):
        def unique(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError(f'Duplicate JSON field: {key}')
                result[key] = value
            return result
        raw = json.loads(Path(path).read_text(), object_pairs_hook=unique)
        if not isinstance(raw, list):
            raise ValueError('Notebook must be a JSON list of claims')
        try:
            return cls(Claim(**row) for row in raw)
        except TypeError as exc:
            raise ValueError('Invalid claim fields') from exc

    def query(self, subject, key, *, valid_on, known_on=None):
        day(valid_on)
        if known_on is not None:
            day(known_on)
        if not all(isinstance(v, str) and v.strip() for v in (subject, key)):
            raise ValueError('subject and key must be nonempty text')
        visible = [c for c in self._claims
                   if known_on is None or c.recorded_on <= known_on]
        superseded = {c.corrects for c in visible if c.corrects is not None}
        active = [c for c in visible if c.id not in superseded
                  and c.subject == subject and c.key == key
                  and c.valid_from <= valid_on
                  and (c.valid_to is None or valid_on < c.valid_to)]
        values = sorted({c.value for c in active})
        status = 'unknown' if not values else 'known' if len(values) == 1 else 'conflict'
        evidence = []
        for claim in active:
            chain = []
            previous = claim.corrects
            while previous is not None:
                ancestor = self._by_id[previous]
                chain.append(asdict(ancestor))
                previous = ancestor.corrects
            evidence.append(dict(claim=asdict(claim), correction_history=chain))
        return dict(subject=subject, key=key, valid_on=valid_on,
                    known_on=known_on, knowledge_scope='all_loaded_records' if known_on is None else 'as_of_date',
                    status=status, value=values[0] if status == 'known' else None,
                    alternatives=values if status == 'conflict' else [],
                    evidence=evidence, mechanism='deterministic_claim_resolution')
