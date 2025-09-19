"""Flask based web interface for the Codex."""

from __future__ import annotations

from typing import Iterable, Optional

from flask import Flask, abort, current_app, jsonify, render_template, request

from .core import Codex


def create_app(codex: Optional[Codex] = None) -> Flask:
    """Create a configured :class:`~flask.Flask` application.

    Parameters
    ----------
    codex:
        Optional pre-configured :class:`~codex.core.Codex` instance. When
        omitted a new instance backed by the default JSON file is used.
    """

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config["CODEX"] = codex or Codex()

    @app.context_processor
    def inject_globals() -> dict[str, Iterable[str]]:
        codex_obj = _get_codex()
        return {"codex_categories": codex_obj.categories()}

    @app.route("/")
    def index() -> str:
        codex_obj = _get_codex()
        query = request.args.get("q", "").strip() or None
        category = request.args.get("category") or None
        entries = codex_obj.search(query, category=category)
        return render_template(
            "index.html",
            entries=entries,
            active_category=category,
            query=query or "",
            total=len(entries),
        )

    @app.route("/entries/<string:identifier>")
    def entry_detail(identifier: str) -> str:
        codex_obj = _get_codex()
        entry = codex_obj.get_entry(identifier)
        if entry is None:
            abort(404)
        related = [
            related_entry
            for related_entry in codex_obj.search(category=entry.category)
            if related_entry.identifier != entry.identifier
        ][:3]
        return render_template(
            "entry_detail.html",
            entry=entry,
            related_entries=related,
        )

    @app.route("/api/entries")
    def api_entries():
        codex_obj = _get_codex()
        query = request.args.get("q", "").strip() or None
        category = request.args.get("category") or None
        entries = codex_obj.search(query, category=category)
        return jsonify([entry.to_dict() for entry in entries])

    @app.route("/api/entries/<string:identifier>")
    def api_entry(identifier: str):
        codex_obj = _get_codex()
        entry = codex_obj.get_entry(identifier)
        if entry is None:
            abort(404)
        return jsonify(entry.to_dict())

    @app.errorhandler(404)
    def not_found(_: Exception):
        return render_template("404.html"), 404

    return app


def _get_codex() -> Codex:
    """Return the configured :class:`Codex` instance for the app."""

    codex_obj = current_app.config.get("CODEX")
    if not isinstance(codex_obj, Codex):
        raise RuntimeError("Codex instance missing from application configuration")
    return codex_obj
