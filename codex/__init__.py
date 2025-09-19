"""Codex package providing a lightweight knowledge base and web UI."""

from .core import Codex, Entry

try:  # pragma: no cover - exercised implicitly by imports
    from .web import create_app
except ModuleNotFoundError as exc:  # pragma: no cover - import guard
    def create_app(*args, **kwargs):  # type: ignore[override]
        raise ModuleNotFoundError(
            "Flask is required for the web interface. Install the optional dependencies to use `create_app`."
        ) from exc

__all__ = ["Codex", "Entry", "create_app"]
