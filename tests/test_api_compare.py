def test_compare_routers_returns_grouped_rows(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/compare?slugs=asus-rt-be88u")

    assert response.status_code == 200
    data = response.get_json()
    assert data["routers"][0]["slug"] == "asus-rt-be88u"
    assert data["groups"][0]["group"] == "价格"
    assert data["groups"][0]["items"][0]["label"] == "全新参考价"
    assert data["groups"][0]["items"][0]["values"] == [1999]


def test_compare_routers_rejects_missing_required_slugs(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/compare")

    assert response.status_code == 422
    data = response.get_json()
    assert data["message"] == "Validation error"
    assert "slugs" in data["detail"]["query"]


def test_compare_routers_rejects_duplicate_slugs(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/compare?slugs=asus-rt-be88u,asus-rt-be88u")

    assert response.status_code == 400
    data = response.get_json()
    assert data["message"] == "duplicate slugs are not allowed"
