from __future__ import annotations

from app.models import Cpu, Router
from app.services.query.router_query_service import load_router_context, serialize_router_list_item


def serialize_cpu(cpu: Cpu) -> dict:
    return {
        "id": cpu.id,
        "slug": cpu.slug,
        "vendor": cpu.vendor,
        "model_name": cpu.model_name,
        "display_name": cpu.display_name,
        "architecture": cpu.architecture,
        "core_count": cpu.core_count,
        "thread_count": cpu.thread_count,
        "base_freq_ghz": float(cpu.base_freq_ghz) if cpu.base_freq_ghz is not None else None,
        "boost_freq_ghz": float(cpu.boost_freq_ghz) if cpu.boost_freq_ghz is not None else None,
        "process_nm": cpu.process_nm,
        "launch_date": cpu.launch_date.isoformat() if cpu.launch_date else None,
        "single_core_score": float(cpu.single_core_score) if cpu.single_core_score is not None else None,
        "multi_core_score": float(cpu.multi_core_score) if cpu.multi_core_score is not None else None,
        "score_source": cpu.score_source,
        "score_date": cpu.score_date.isoformat() if cpu.score_date else None,
        "intro_short": cpu.intro_short,
        "intro_full": cpu.intro_full,
    }


def _cpu_score_column(score_type: str):
    if score_type == "multi":
        return Cpu.multi_core_score
    if score_type == "single":
        return Cpu.single_core_score
    raise ValueError(f"invalid score_type: {score_type}")


def list_cpus(page: int, per_page: int, score_type: str = "single"):
    score_column = _cpu_score_column(score_type)
    return Cpu.query.order_by(score_column.desc().nullslast(), Cpu.id.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False,
    )


def get_cpu_by_slug(slug: str) -> Cpu | None:
    return Cpu.query.filter_by(slug=slug).first()


def list_cpu_routers(cpu: Cpu) -> list[Router]:
    return (
        Router.query.filter_by(cpu_id=cpu.id)
        .order_by(Router.sort_order.asc(), Router.id.asc())
        .all()
    )


def serialize_cpu_routers(cpu: Cpu) -> list[dict]:
    routers = list_cpu_routers(cpu)
    price_map, highlight_map = load_router_context(routers)
    return [
        serialize_router_list_item(
            router,
            price_map=price_map.get(router.id),
            highlights=highlight_map.get(router.id),
        )
        for router in routers
    ]
