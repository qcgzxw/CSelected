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
    from app.models import Brand, Cpu, Router, RouterHighlight, RouterPrice, RouterSpec

    brand = Brand(slug="asus", name_cn="华硕", display_name="ASUS")
    cpu = Cpu(slug="bcm4916", vendor="Broadcom", model_name="BCM4916", display_name="Broadcom BCM4916")
    db_session.add_all([brand, cpu])
    db_session.commit()

    router = Router(
        brand=brand,
        cpu=cpu,
        slug="asus-rt-be88u",
        model_name="RT-BE88U",
        display_name="ASUS RT-BE88U",
        product_type="router",
    )
    db_session.add(router)
    db_session.commit()

    db_session.add(
        RouterSpec(
            router=router,
            ram_mb=1024,
            flash_mb=256,
        )
    )
    db_session.add(
        RouterPrice(
            router=router,
            price_type="new",
            merchant="jd",
            price_cny=1999,
            is_current=True,
        )
    )
    db_session.add(
        RouterHighlight(
            router=router,
            key="wifi7",
            label="WiFi 7",
        )
    )
    db_session.commit()

    stored = db_session.get(Router, router.id)

    assert stored.specs.ram_mb == 1024
    assert stored.cpu.slug == "bcm4916"
    assert stored.prices.count() == 1
    assert stored.highlights.count() == 1
