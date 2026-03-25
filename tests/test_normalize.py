from importlib import import_module

import pytest


def test_legacy_normalize_pipeline_is_no_longer_importable():
    with pytest.raises(ImportError):
        import_module("app.services.normalize.normalize_router_records")
