"""Core data structures and helpers for the Codex knowledge base."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass(frozen=True)
class Entry:
    """A single codex entry.

    Attributes
    ----------
    identifier:
        Stable identifier for the entry. Used in URLs.
    title:
        Human readable entry title.
    category:
        Top level grouping used to filter entries.
    summary:
        Short summary displayed in listings.
    content:
        Detailed body text shown on the entry page.
    tags:
        Lightweight free-form tags to improve search results.
    """

    identifier: str
    title: str
    category: str
    summary: str
    content: str
    tags: List[str]

    @classmethod
    def from_dict(cls, payload: dict) -> "Entry":
        """Create an :class:`Entry` from a JSON compatible mapping."""

        tags = payload.get("tags") or []
        if not isinstance(tags, Iterable) or isinstance(tags, (str, bytes)):
            raise TypeError("tags must be a list of strings")
        normalized_tags = [str(tag) for tag in tags]
        return cls(
            identifier=str(payload["id"]),
            title=str(payload["title"]),
            category=str(payload["category"]),
            summary=str(payload["summary"]),
            content=str(payload["content"]),
            tags=normalized_tags,
        )

    def to_dict(self) -> dict:
        """Return a JSON serialisable representation of the entry."""

        return {
            "id": self.identifier,
            "title": self.title,
            "category": self.category,
            "summary": self.summary,
            "content": self.content,
            "tags": list(self.tags),
        }


class Codex:
    """In-memory codex backed by a JSON file."""

    def __init__(self, data_source: Optional[str | Path] = None) -> None:
        base_path = Path(__file__).resolve().parent
        self._data_source = Path(data_source) if data_source else base_path / "data" / "codex.json"
        self._entries_by_id: dict[str, Entry] = {}
        self.reload()

    @property
    def data_source(self) -> Path:
        """Path to the JSON file backing this codex."""

        return self._data_source

    def reload(self) -> None:
        """Reload entries from disk."""

        with self._data_source.open("r", encoding="utf-8") as handle:
            raw_entries = json.load(handle)
        entries = [Entry.from_dict(item) for item in raw_entries]
        self._entries_by_id = {entry.identifier: entry for entry in entries}

    def list_entries(self) -> List[Entry]:
        """Return all entries ordered by title."""

        return sorted(self._entries_by_id.values(), key=lambda entry: entry.title.lower())

    def categories(self) -> List[str]:
        """Return all categories known to the codex."""

        return sorted({entry.category for entry in self._entries_by_id.values()})

    def get_entry(self, identifier: str) -> Optional[Entry]:
        """Return an entry by identifier if it exists."""

        return self._entries_by_id.get(str(identifier))

    def search(self, query: Optional[str] = None, *, category: Optional[str] = None) -> List[Entry]:
        """Return entries matching the provided query and category.

        Parameters
        ----------
        query:
            Text snippet to look for in title, summary, content or tags. ``None``
            or an empty string disable textual filtering.
        category:
            Optional category filter. Matching is case insensitive.
        """

        entries = self.list_entries()
        if category:
            category_lower = category.lower()
            entries = [entry for entry in entries if entry.category.lower() == category_lower]
        if query:
            needle = query.lower()
            entries = [entry for entry in entries if _matches_query(entry, needle)]
        return entries


def _matches_query(entry: Entry, needle: str) -> bool:
    """Return ``True`` when the entry contains ``needle`` in textual fields."""

    haystacks = [entry.title, entry.summary, entry.content]
    return any(needle in value.lower() for value in haystacks) or any(
        needle in tag.lower() for tag in entry.tags
    )
