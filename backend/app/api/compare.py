from flask import Blueprint, jsonify, request
from app.models.router import Router


compare_bp = Blueprint('compare', __name__)


@compare_bp.route('/compare', methods=['GET'])
def compare_routers():
    slugs_param = request.args.get('slugs', '')
    slugs = [s.strip() for s in slugs_param.split(',') if s.strip()][:3]

    if not slugs:
        return jsonify({
            'error': {'code': 'INVALID_PARAMS', 'message': '请提供对比型号'}
        }), 400

    routers = Router.query.filter(Router.slug.in_(slugs)).all()

    if len(routers) == 0:
        return jsonify({
            'error': {'code': 'NOT_FOUND', 'message': '部分型号不存在'}
        }), 404

    conclusion = _generate_conclusion(routers)

    return jsonify({
        'data': {
            'routers': [r.to_dict() for r in routers],
            'conclusion': conclusion
        },
        'meta': {'total': len(routers), 'page': 1, 'per_page': len(routers)}
    })


def _generate_conclusion(routers):
    if len(routers) < 2:
        return None

    winner_by_price = min(routers, key=lambda r: r.price_cny or 999999)
    winner_by_cpu = max(routers, key=lambda r: r.cpu_score or 0)
    winner_by_signal = max(routers, key=lambda r: r.signal_score or 0)

    return {
        'best_value': winner_by_price.slug,
        'best_performance': winner_by_cpu.slug,
        'best_signal': winner_by_signal.slug,
        'summary': (
            f"性价比推荐：{winner_by_price.brand} {winner_by_price.model}，"
            f"性能最强：{winner_by_cpu.brand} {winner_by_cpu.model}，"
            f"信号最佳：{winner_by_signal.brand} {winner_by_signal.model}"
        )
    }
