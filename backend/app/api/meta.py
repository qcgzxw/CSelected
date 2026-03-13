from flask import Blueprint, jsonify
from app.models.router import Router
from sqlalchemy import func


meta_bp = Blueprint('meta', __name__)


@meta_bp.route('/meta/filters', methods=['GET'])
def get_filter_options():
    brands = [
        row[0] for row in
        Router.query.with_entities(Router.brand).distinct().order_by(Router.brand).all()
        if row[0]
    ]

    cpu_models = [
        row[0] for row in
        Router.query.with_entities(Router.cpu_model).filter(
            Router.cpu_model.isnot(None)
        ).distinct().order_by(Router.cpu_model).all()
        if row[0]
    ]

    price_range = Router.query.with_entities(
        func.min(Router.price_cny),
        func.max(Router.price_cny)
    ).first()

    return jsonify({
        'data': {
            'brands': brands,
            'cpu_models': cpu_models,
            'wifi_generations': ['WiFi5', 'WiFi6', 'WiFi6E', 'WiFi7'],
            'flashable_options': ['yes', 'no', 'unknown'],
            'price_range': {
                'min': price_range[0] or 0,
                'max': price_range[1] or 0
            }
        },
        'meta': {'total': 5, 'page': 1, 'per_page': 5}
    })
