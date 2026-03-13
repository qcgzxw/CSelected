import pytest
from app import db
from app.models.router import Router


def _make_router(id, slug, brand, model, **kwargs):
    return Router(id=id, slug=slug, brand=brand, model=model, **kwargs)


def test_compare_routers(client, app):
    with app.app_context():
        r1 = _make_router('r1', 'router1', '小米', 'AX3', cpu_score=80, signal_score=75, price_cny=200)
        r2 = _make_router('r2', 'router2', '华硕', 'AX86U', cpu_score=90, signal_score=85, price_cny=500)
        db.session.add_all([r1, r2])
        db.session.commit()

    response = client.get('/api/compare?slugs=router1,router2')
    assert response.status_code == 200
    data = response.get_json()
    assert 'routers' in data['data']
    assert 'conclusion' in data['data']
    assert len(data['data']['routers']) == 2


def test_compare_conclusion_content(client, app):
    with app.app_context():
        r1 = _make_router('cr1', 'cheap', '小米', 'AX3', cpu_score=60, signal_score=55, price_cny=100)
        r2 = _make_router('cr2', 'powerful', '华硕', 'GT-AX6000', cpu_score=95, signal_score=92, price_cny=1000)
        db.session.add_all([r1, r2])
        db.session.commit()

    response = client.get('/api/compare?slugs=cheap,powerful')
    data = response.get_json()
    conclusion = data['data']['conclusion']
    assert conclusion['best_value'] == 'cheap'        # lowest price
    assert conclusion['best_performance'] == 'powerful'  # highest cpu_score
    assert conclusion['best_signal'] == 'powerful'    # highest signal_score


def test_compare_no_slugs(client):
    response = client.get('/api/compare')
    assert response.status_code == 400
    data = response.get_json()
    assert data['error']['code'] == 'INVALID_PARAMS'


def test_compare_not_found(client):
    response = client.get('/api/compare?slugs=nonexistent')
    assert response.status_code == 404
