import app.models as models


def test_flattened_model_exports_are_available():
    brand = models.Brand
    cpu = models.Cpu
    router = models.Router
    router_spec = models.RouterSpec
    router_price = models.RouterPrice
    router_highlight = models.RouterHighlight

    assert brand.__name__ == "Brand"
    assert cpu.__name__ == "Cpu"
    assert router.__name__ == "Router"
    assert router_spec.__name__ == "RouterSpec"
    assert router_price.__name__ == "RouterPrice"
    assert router_highlight.__name__ == "RouterHighlight"


def test_legacy_layered_model_exports_are_gone():
    assert not hasattr(models, "CpuChip")
    assert not hasattr(models, "RouterModel")
    assert not hasattr(models, "RouterScore")
    assert not hasattr(models, "RouterEditorial")
    assert not hasattr(models, "RouterFirmwareSupport")
    assert not hasattr(models, "RouterCommerceLink")


def test_router_model_should_expose_price_and_highlight_relationships():
    assert models.Router.prices.property.mapper.class_ is models.RouterPrice
    assert models.Router.highlights.property.mapper.class_ is models.RouterHighlight
