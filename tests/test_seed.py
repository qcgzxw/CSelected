def test_seed_demo_data_populates_fixed_catalog(app):
    from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice
    from app.seeds.demo_data import seed_demo_data

    summary = seed_demo_data(reset=True)

    assert summary["brands"] == 3
    assert summary["cpus"] == 4
    assert summary["routers"] == 4
    assert summary["router_prices"] == 8
    assert summary["router_highlights"] == 16

    assert Brand.query.count() == 3
    assert Cpu.query.count() == 4
    assert Router.query.count() == 4
    assert RouterPrice.query.count() == 8
    assert RouterHighlight.query.count() == 16


def test_seed_demo_command_populates_fixed_catalog(cli_runner, app):
    from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice

    result = cli_runner.invoke(args=["seed-demo", "--reset"])

    assert result.exit_code == 0
    assert "3 brands" in result.output
    assert "4 cpus" in result.output
    assert "4 routers" in result.output
    assert "8 prices" in result.output
    assert "16 highlights" in result.output
    assert Brand.query.count() == 3
    assert Cpu.query.count() == 4
    assert Router.query.count() == 4
    assert RouterPrice.query.count() == 8
    assert RouterHighlight.query.count() == 16


def test_seed_demo_data_creates_current_prices_and_tags(app):
    from app.models import Router, RouterHighlight, RouterPrice
    from app.seeds.demo_data import seed_demo_data

    seed_demo_data(reset=True)

    router = Router.query.filter_by(slug="asus-rt-be88u").one()
    prices = {price.price_type: price.price_cny for price in router.prices.order_by(RouterPrice.id.asc()).all()}
    tags = [highlight.label for highlight in router.highlights.order_by(RouterHighlight.sort_order.asc()).all()]

    assert prices == {"new": 1999, "used": 1350}
    assert tags == ["WiFi 7", "2.5G 网口", "10G 网口", "USB 3.0"]
