def test_compare_routers_returns_grouped_rows(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/compare?slugs=asus-rt-be88u")

    assert response.status_code == 200
    row = response.get_json()["items"][0]
    assert row["routers"][0]["slug"] == "asus-rt-be88u"
    assert row["groups"][0]["group"] == "价格"
    assert row["groups"][0]["items"][0]["label"] == "全新参考价"
    assert row["groups"][0]["items"][0]["values"] == [1999]


def test_compare_routers_rejects_missing_slugs(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/compare?slugs=asus-rt-be88u,missing-slug")

    assert response.status_code == 404
    data = response.get_json()["error"]
    assert data["code"] == "NOT_FOUND"
    assert "missing-slug" in data["message"]


def test_compare_routers_rejects_duplicate_slugs(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/compare?slugs=asus-rt-be88u,asus-rt-be88u")

    assert response.status_code == 400
    data = response.get_json()["error"]
    assert data["code"] == "BAD_REQUEST"
    assert "duplicate slugs" in data["message"]
