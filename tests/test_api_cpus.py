from datetime import date

from app.models import Cpu


def test_get_cpu_rankings_supports_single_and_multi_scores(client, db_session, sample_catalog_data):
    db_session.add(
        Cpu(
            slug="ipq5322",
            vendor="Qualcomm",
            model_name="IPQ5322",
            display_name="Qualcomm IPQ5322",
            architecture="ARMv8",
            core_count=4,
            thread_count=4,
            base_freq_ghz=1.8,
            boost_freq_ghz=2.2,
            process_nm=14,
            launch_date=date(2023, 1, 1),
            single_core_score=470,
            multi_core_score=1600,
            score_source="public benchmark aggregate",
            score_date=date(2023, 1, 15),
            intro_short="适合 Mesh 路由器的 Qualcomm SoC",
            intro_full="Qualcomm IPQ5322 is a common platform for mesh-oriented WiFi 7 routers.",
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


def test_get_cpu_rankings_rejects_invalid_score_type(client, db_session, sample_catalog_data):
    response = client.get("/api/cpus/rankings?score_type=singel")

    assert response.status_code == 400
    data = response.get_json()["error"]
    assert data["code"] == "BAD_REQUEST"
    assert data["message"] == "invalid score_type"


def test_get_cpu_detail_returns_benchmark_sections(client, db_session, sample_catalog_data):
    response = client.get("/api/cpus/bcm4916")

    assert response.status_code == 200
    data = response.get_json()["item"]
    assert data["vendor"] == "Broadcom"
    assert data["model_name"] == "BCM4916"
    assert data["single_core_score"] == 520
    assert data["multi_core_score"] == 1810
    assert data["intro_short"] == "适合路由器场景的 Broadcom SoC"
    assert data["score_source"] == "public benchmark aggregate"


def test_get_cpu_routers_returns_router_cards(client, db_session, sample_catalog_data):
    response = client.get("/api/cpus/bcm4916/routers")

    assert response.status_code == 200
    data = response.get_json()
    item = data["items"][0]
    assert data["meta"]["total"] == 1
    assert item["slug"] == "asus-rt-be88u"
    assert item["price"]["new"]["price_cny"] == 1999
    assert item["tags"] == ["WiFi 7", "2.5G 网口", "10G 网口", "USB 3.0"]
