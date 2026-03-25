from app.models import CpuChip


def test_get_cpu_rankings_supports_single_and_multi_scores(client, db_session, sample_catalog_data):
    db_session.add(
        CpuChip(
            slug="ipq5322",
            vendor="Qualcomm",
            model_name="IPQ5322",
            display_name="Qualcomm IPQ5322",
            architecture="ARMv8",
            core_count=4,
            thread_count=4,
            base_freq_ghz=1.8,
            max_freq_ghz=2.2,
            process_nm=14,
            cpu_score=80.0,
            tier_rank=20,
            launch_year=2023,
        )
    )
    db_session.commit()

    single_response = client.get("/api/cpus/rankings?score_type=single")
    multi_response = client.get("/api/cpus/rankings?score_type=multi")

    assert single_response.status_code == 200
    assert multi_response.status_code == 200

    single_data = single_response.get_json()
    multi_data = multi_response.get_json()
    assert len(single_data["items"]) == 2
    assert len(multi_data["items"]) == 2
    assert single_data["items"][0]["slug"] == "bcm4916"
    assert single_data["items"][1]["slug"] == "ipq5322"
    assert single_data["items"][0]["single_core_score"] >= single_data["items"][1]["single_core_score"]
    assert multi_data["items"][0]["multi_core_score"] >= multi_data["items"][1]["multi_core_score"]


def test_get_cpu_detail_returns_benchmark_sections(client, db_session, sample_catalog_data):
    response = client.get("/api/cpus/bcm4916")

    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["single_core_score"] == 520
    assert data["multi_core_score"] == 1810
    assert data["intro_short"] == "适合路由器场景的 Broadcom SoC"


def test_get_cpu_routers_returns_router_cards(client, db_session, sample_catalog_data):
    response = client.get("/api/cpus/bcm4916/routers")

    assert response.status_code == 200
    data = response.get_json()
    item = data["items"][0]
    assert data["meta"]["total"] == 1
    assert item["slug"] == "asus-rt-be88u"
    assert item["price"]["new"]["price_cny"] == 1999
