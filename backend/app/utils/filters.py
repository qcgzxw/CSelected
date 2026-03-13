from flask import request
from app.models.router import Router


def apply_router_filters(query):
    """Apply query parameter filters to router query."""
    brand = request.args.get('brand')
    if brand:
        query = query.filter(Router.brand == brand)

    wifi_gen = request.args.get('wifi_generation')
    if wifi_gen:
        query = query.filter(Router.wifi_generation == wifi_gen)

    flashable = request.args.get('flashable')
    if flashable:
        query = query.filter(Router.flashable == flashable)

    cpu_model = request.args.get('cpu_model')
    if cpu_model:
        query = query.filter(Router.cpu_model.ilike(f'%{cpu_model}%'))

    min_price = request.args.get('min_price', type=int)
    if min_price is not None:
        query = query.filter(Router.price_cny >= min_price)

    max_price = request.args.get('max_price', type=int)
    if max_price is not None:
        query = query.filter(Router.price_cny <= max_price)

    return query


def apply_sorting(query):
    """Apply sorting to the query. Format: field:direction"""
    sort = request.args.get('sort', 'cpu_score:desc')

    sort_mapping = {
        'cpu_score:desc': Router.cpu_score.desc(),
        'cpu_score:asc': Router.cpu_score.asc(),
        'signal_score:desc': Router.signal_score.desc(),
        'signal_score:asc': Router.signal_score.asc(),
        'price_cny:desc': Router.price_cny.desc(),
        'price_cny:asc': Router.price_cny.asc(),
        'updated_at:desc': Router.updated_at.desc(),
    }

    order = sort_mapping.get(sort, Router.cpu_score.desc())
    return query.order_by(order)
