def test_get_router_rankings_by_overall_score(client, db_session, sample_catalog_data):
    response = client.get("/api/rankings/routers?rank_type=overall&limit=10")

    assert response.status_code == 200
    data = response.get_json()
    assert data["meta"]["total"] == 1
    assert data["items"][0]["slug"] == "asus-rt-be88u"
    assert float(data["items"][0]["overall_score"]) == 90.1
