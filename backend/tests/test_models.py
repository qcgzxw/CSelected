import pytest
from app.models.router import Router


def test_router_to_dict(app):
    with app.app_context():
        from app import db
        router = Router(
            id='xiaomi-ax9000',
            slug='xiaomi-ax9000',
            brand='小米',
            model='AX9000',
            price_cny=999
        )
        db.session.add(router)
        db.session.commit()

        result = router.to_dict()
        assert result['id'] == 'xiaomi-ax9000'
        assert result['brand'] == '小米'
        assert result['model'] == 'AX9000'
        assert result['price_cny'] == 999
        assert 'commerce' in result
        assert isinstance(result['specs'], dict)
        assert isinstance(result['content'], dict)


def test_router_default_values(app):
    with app.app_context():
        from app import db
        router = Router(
            id='test-defaults',
            slug='test-defaults',
            brand='测试品牌',
            model='型号A',
        )
        db.session.add(router)
        db.session.commit()

        result = router.to_dict()
        assert result['flashable'] == 'unknown'
        assert result['cpu_score'] == 0
        assert result['signal_score'] == 0
        assert result['content'] == {'pros': [], 'cons': []}
