from __future__ import annotations

from flask import Blueprint, jsonify, make_response


docs_bp = Blueprint("docs_v2", __name__)


def build_openapi_spec() -> dict:
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "CSelected Backend V2 API",
            "version": "0.1.0",
            "description": "Router directory, ingestion, normalization, and extraction APIs.",
        },
        "paths": {
            "/api/routers": {
                "get": {
                    "summary": "List router models",
                    "parameters": [
                        {"name": "page", "in": "query", "schema": {"type": "integer"}},
                        {"name": "per_page", "in": "query", "schema": {"type": "integer"}},
                        {"name": "brand", "in": "query", "schema": {"type": "string"}},
                    ],
                }
            },
            "/api/routers/{slug}": {
                "get": {
                    "summary": "Get router detail",
                    "parameters": [
                        {
                            "name": "slug",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                }
            },
            "/api/routers/compare": {"get": {"summary": "Compare selected routers"}},
            "/api/brands": {"get": {"summary": "List brands"}},
            "/api/brands/{slug}": {"get": {"summary": "Get brand detail"}},
            "/api/cpus": {"get": {"summary": "List CPU chips"}},
            "/api/cpus/{slug}": {"get": {"summary": "Get CPU detail"}},
            "/api/cpus/{slug}/routers": {"get": {"summary": "List routers by CPU"}},
            "/api/rankings/routers": {"get": {"summary": "Get router rankings"}},
            "/api/meta/filters": {"get": {"summary": "Get router filter metadata"}},
            "/api/ingestion/source-pages": {"post": {"summary": "Create source page"}},
            "/api/ingestion/raw-router-records": {"post": {"summary": "Create raw router record"}},
            "/api/ingestion/normalize": {"post": {"summary": "Normalize raw router records"}},
        },
    }


@docs_bp.get("/api/openapi.json")
def get_openapi_json():
    return jsonify(build_openapi_spec())


@docs_bp.get("/api/apidocs")
def get_apidocs():
    html = """<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <title>CSelected API Docs</title>
    <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
  </head>
  <body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
    <script>
      window.onload = function() {
        window.ui = SwaggerUIBundle({
          url: '/api/openapi.json',
          dom_id: '#swagger-ui'
        });
      };
    </script>
  </body>
</html>"""
    response = make_response(html, 200)
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    return response
