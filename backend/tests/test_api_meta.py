import pytest
from app import db
from app.models.router import Router


def _make_router(id, slug, brand, model, **kwargs):
    return Router(id=id, slug=slug, brand=brand, model=model, **kwargs)


def test_get_filter_options(client, app):
    with app.app_context():
        r = _make_router('f1', 'f1', '小米', 'AX3',
                         wifi_generation='WiFi6', cpu_model='IPQ6000', price_cny=199)
        db.session.add(r)
        db.session.commit()

    response = client.get('/api/meta/filters')
    assert response.status_code == 200
    data = response.get_json()
    assert 'brands' in data['data']
    assert '小米' in data['data']['brands']
    assert 'wifi_generations' in data['data']
    assert 'flashable_options' in data['data']
    assert 'price_range' in data['data']


def test_filter_options_structure(client):
    response = client.get('/api/meta/filters')
    data = response.get_json()['data']
    assert isinstance(data['brands'], list)
    assert isinstance(data['cpu_models'], list)
    assert isinstance(data['wifi_generations'], list)
    assert isinstance(data['flashable_options'], list)
    assert 'min' in data['price_range']
    assert 'max' in data['price_range']


def test_filter_options_wifi_generations(client):
    response = client.get('/api/meta/filters')
    data = response.get_json()['data']
    assert 'WiFi6' in data['wifi_generations']
    assert 'WiFi7' in data['wifi_generations']
