def test_get_cpus_returns_cpu_list(client, db_session, sample_catalog_data):
    response = client.get("/api/cpus")

    assert response.status_code == 200
    data = response.get_json()
    assert data["meta"]["total"] == 1
    assert data["items"][0]["slug"] == "bcm4916"
    assert data["items"][0]["architecture"] == "ARMv8"
    assert data["items"][0]["core_count"] == 4


def test_get_cpu_detail_returns_single_item(client, db_session, sample_catalog_data):
    response = client.get("/api/cpus/bcm4916")

    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["vendor"] == "Broadcom"
    assert data["model_name"] == "BCM4916"
    assert data["aliases"] == ["BCM4916"]


def test_get_cpu_routers_returns_related_router_models(client, db_session, sample_catalog_data):
    response = client.get("/api/cpus/bcm4916/routers")

    assert response.status_code == 200
    data = response.get_json()
    assert data["meta"]["total"] == 1
    assert data["items"][0]["slug"] == "asus-rt-be88u"
