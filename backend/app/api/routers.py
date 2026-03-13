from flask import Blueprint, jsonify, request
from app.models.router import Router
from app.utils.filters import apply_router_filters, apply_sorting


routers_bp = Blueprint('routers', __name__)


@routers_bp.route('/routers', methods=['GET'])
def get_routers():
    query = Router.query
    query = apply_router_filters(query)
    query = apply_sorting(query)

    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)

    if per_page < 1:
        return jsonify({'error': {'code': 'INVALID_PARAMS', 'message': 'per_page must be between 1 and 100'}}), 400

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'data': [router.to_dict() for router in pagination.items],
        'meta': {
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    })


@routers_bp.route('/routers/<slug>', methods=['GET'])
def get_router_detail(slug):
    router = Router.query.filter_by(slug=slug).first()
    if router is None:
        return jsonify({'error': {'code': 'NOT_FOUND', 'message': '路由器不存在'}}), 404
    return jsonify({
        'data': router.to_dict(),
        'meta': {'total': 1, 'page': 1, 'per_page': 1}
    })
