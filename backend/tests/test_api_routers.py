import pytest
from app import db
from app.models.router import Router


def _make_router(id, slug, brand, model, **kwargs):
    return Router(id=id, slug=slug, brand=brand, model=model, **kwargs)


def test_get_routers_list(client):
    response = client.get('/api/routers')
    assert response.status_code == 200
    data = response.get_json()
    assert 'data' in data
    assert 'meta' in data
    assert isinstance(data['data'], list)


def test_get_routers_with_brand_filter(client, app):
    with app.app_context():
        r1 = _make_router('t1', 'test1', '小米', 'AX3')
        r2 = _make_router('t2', 'test2', '华硕', 'AX86U')
        db.session.add_all([r1, r2])
        db.session.commit()

    response = client.get('/api/routers?brand=小米')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['data']) == 1
    assert data['data'][0]['brand'] == '小米'


def test_get_routers_with_wifi_filter(client, app):
    with app.app_context():
        r1 = _make_router('t3', 'test3', '小米', 'AX3', wifi_generation='WiFi6')
        r2 = _make_router('t4', 'test4', '小米', 'AX9000', wifi_generation='WiFi7')
        db.session.add_all([r1, r2])
        db.session.commit()

    response = client.get('/api/routers?wifi_generation=WiFi7')
    data = response.get_json()
    assert len(data['data']) == 1
    assert data['data'][0]['wifi_generation'] == 'WiFi7'


def test_get_routers_pagination(client, app):
    with app.app_context():
        for i in range(5):
            db.session.add(_make_router(f'page-{i}', f'page-{i}', '测试', f'型号{i}'))
        db.session.commit()

    response = client.get('/api/routers?per_page=2&page=1')
    data = response.get_json()
    assert len(data['data']) == 2
    assert data['meta']['total'] == 5
    assert data['meta']['pages'] == 3


def test_get_router_detail(client, app):
    with app.app_context():
        r = _make_router(
            'xiaomi-ax9000', 'xiaomi-ax9000', '小米', 'AX9000',
            content={'pros': ['性能强'], 'cons': ['发热']}
        )
        db.session.add(r)
        db.session.commit()

    response = client.get('/api/routers/xiaomi-ax9000')
    assert response.status_code == 200
    data = response.get_json()
    assert data['data']['slug'] == 'xiaomi-ax9000'
    assert 'commerce' in data['data']


def test_get_router_detail_not_found(client):
    response = client.get('/api/routers/nonexistent-slug')
    assert response.status_code == 404
    data = response.get_json()
    assert data['error']['code'] == 'NOT_FOUND'
