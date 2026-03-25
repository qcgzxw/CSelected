from __future__ import annotations

from flask import jsonify


def ok_item(item: dict, status_code: int = 200):
    return jsonify({"item": item}), status_code


def ok_items(items: list[dict], meta: dict | None = None, status_code: int = 200):
    return jsonify({"items": items, "meta": meta or {"total": len(items)}}), status_code


def error_response(code: str, message: str, status_code: int):
    return jsonify({"error": {"code": code, "message": message}}), status_code
