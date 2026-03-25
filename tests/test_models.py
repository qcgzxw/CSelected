import pytest
from sqlalchemy.exc import IntegrityError


def test_brand_slug_must_be_unique(db_session):
    from app.models import Brand

    brand_a = Brand(slug="asus", name_cn="华硕", display_name="ASUS")
    brand_b = Brand(slug="asus", name_cn="华硕重复", display_name="ASUS Duplicate")

    db_session.add(brand_a)
    db_session.commit()

    db_session.add(brand_b)
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_router_model_supports_one_to_one_detail_tables(db_session):
    from app.models import Brand, RouterEditorial, RouterModel, RouterScore, RouterSpec

    brand = Brand(slug="asus", name_cn="华硕", display_name="ASUS")
    db_session.add(brand)
    db_session.commit()

    router = RouterModel(
        brand_id=brand.id,
        slug="asus-rt-be88u",
        model_name="RT-BE88U",
        display_name="ASUS RT-BE88U",
        product_type="router",
    )
    db_session.add(router)
    db_session.commit()

    db_session.add(
        RouterSpec(
            router_model_id=router.id,
            ram_mb=1024,
            flash_mb=256,
        )
    )
    db_session.add(
        RouterScore(
            router_model_id=router.id,
            cpu_score=92.5,
            overall_score=90.1,
        )
    )
    db_session.add(
        RouterEditorial(
            router_model_id=router.id,
            short_recommendation="高性能旗舰",
        )
    )
    db_session.commit()

    stored = db_session.get(RouterModel, router.id)

    assert stored.specs.ram_mb == 1024
    assert float(stored.scores.cpu_score) == 92.5
    assert stored.editorial.short_recommendation == "高性能旗舰"
