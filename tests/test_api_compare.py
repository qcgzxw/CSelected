def test_compare_routers_returns_grouped_rows(client, db_session, sample_catalog_data):
    response = client.get("/api/routers/compare?slugs=asus-rt-be88u")

    assert response.status_code == 200
    row = response.get_json()["items"][0]
    assert row["routers"][0]["slug"] == "asus-rt-be88u"
    assert row["groups"][0]["group"] == "价格"
    assert row["groups"][0]["items"][0]["label"] == "全新参考价"
    assert row["groups"][0]["items"][0]["values"] == [1999]
