import pytest
from app import db
from app.models.router import Router


def _make_router(id, slug, brand, model, **kwargs):
    return Router(id=id, slug=slug, brand=brand, model=model, **kwargs)


def test_get_general_ranking(client, app):
    with app.app_context():
        r1 = _make_router('g1', 'r1', '小米', 'AX3', cpu_score=80, signal_score=75, price_cny=200)
        r2 = _make_router('g2', 'r2', '华硕', 'AX86U', cpu_score=90, signal_score=85, price_cny=500)
        db.session.add_all([r1, r2])
        db.session.commit()

    response = client.get('/api/rankings/general')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data['data'], list)
    assert len(data['data']) == 2
    # Higher cpu_score first
    assert data['data'][0]['cpu_score'] >= data['data'][1]['cpu_score']


def test_get_general_ranking_limit(client, app):
    with app.app_context():
        for i in range(5):
            db.session.add(_make_router(f'gen-{i}', f'gen-{i}', '测试', f'型号{i}', price_cny=100+i*50))
        db.session.commit()

    response = client.get('/api/rankings/general?limit=3')
    data = response.get_json()
    assert len(data['data']) <= 3


def test_get_cpu_ranking(client, app):
    with app.app_context():
        r1 = _make_router('cpu1', 'cpu1', '华硕', 'AX86U', cpu_score=90)
        r2 = _make_router('cpu2', 'cpu2', '小米', 'AX9000', cpu_score=75)
        db.session.add_all([r1, r2])
        db.session.commit()

    response = client.get('/api/rankings/cpu')
    assert response.status_code == 200
    data = response.get_json()
    assert data['data'][0]['cpu_score'] >= data['data'][1]['cpu_score']


def test_get_signal_ranking(client, app):
    with app.app_context():
        r1 = _make_router('sig1', 'sig1', '华硕', 'AX86U', signal_score=85)
        r2 = _make_router('sig2', 'sig2', '小米', 'AX3', signal_score=60)
        db.session.add_all([r1, r2])
        db.session.commit()

    response = client.get('/api/rankings/signal')
    assert response.status_code == 200
    data = response.get_json()
    assert data['data'][0]['signal_score'] >= data['data'][1]['signal_score']
