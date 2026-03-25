def test_seed_demo_data_command_populates_core_tables(cli_runner, app, db_session):
    result = cli_runner.invoke(args=["seed-demo-data", "--reset"])

    assert result.exit_code == 0

    from app.models import (
        Brand,
        CpuChip,
        RawRouterRecord,
        RouterEditorial,
        RouterFirmwareSupport,
        RouterModel,
        SourcePage,
        SourceSite,
    )

    assert Brand.query.count() >= 3
    assert CpuChip.query.count() >= 3
    assert RouterModel.query.count() >= 4
    assert RouterEditorial.query.count() >= 4
    assert RouterFirmwareSupport.query.count() >= 4
    assert SourceSite.query.count() >= 4
    assert SourcePage.query.count() >= 6
    assert RawRouterRecord.query.count() >= 4


def test_seeded_data_supports_router_list_api(cli_runner, client, app, db_session):
    seed_result = cli_runner.invoke(args=["seed-demo-data", "--reset"])
    assert seed_result.exit_code == 0

    response = client.get("/api/routers")

    assert response.status_code == 200
    data = response.get_json()
    assert data["meta"]["total"] >= 4
    assert {item["brand"]["slug"] for item in data["items"]}.issuperset({"asus", "tp-link"})
