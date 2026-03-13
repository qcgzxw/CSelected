from flask import Blueprint, jsonify, request
from app.models.router import Router


rankings_bp = Blueprint('rankings', __name__)


@rankings_bp.route('/rankings/general', methods=['GET'])
def get_general_ranking():
    limit = min(request.args.get('limit', 10, type=int), 50)

    routers = Router.query.filter(
        Router.price_cny.isnot(None)
    ).order_by(
        Router.cpu_score.desc(),
        Router.signal_score.desc(),
        Router.price_cny.asc()
    ).limit(limit).all()

    return jsonify({
        'data': [r.to_dict() for r in routers],
        'meta': {'total': len(routers), 'page': 1, 'per_page': limit}
    })


@rankings_bp.route('/rankings/cpu', methods=['GET'])
def get_cpu_ranking():
    limit = min(request.args.get('limit', 10, type=int), 50)

    routers = Router.query.filter(
        Router.cpu_score > 0
    ).order_by(
        Router.cpu_score.desc()
    ).limit(limit).all()

    return jsonify({
        'data': [r.to_dict() for r in routers],
        'meta': {'total': len(routers), 'page': 1, 'per_page': limit}
    })


@rankings_bp.route('/rankings/signal', methods=['GET'])
def get_signal_ranking():
    limit = min(request.args.get('limit', 10, type=int), 50)

    routers = Router.query.filter(
        Router.signal_score > 0
    ).order_by(
        Router.signal_score.desc()
    ).limit(limit).all()

    return jsonify({
        'data': [r.to_dict() for r in routers],
        'meta': {'total': len(routers), 'page': 1, 'per_page': limit}
    })
