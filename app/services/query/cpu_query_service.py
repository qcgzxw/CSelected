from __future__ import annotations

from app.models import CpuChip


def serialize_cpu(cpu: CpuChip) -> dict:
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
        "max_freq_ghz": float(cpu.max_freq_ghz) if cpu.max_freq_ghz is not None else None,
        "process_nm": cpu.process_nm,
        "cpu_score": float(cpu.cpu_score) if cpu.cpu_score is not None else None,
        "tier_rank": cpu.tier_rank,
        "launch_year": cpu.launch_year,
        "aliases": [alias.alias_name for alias in cpu.aliases.all()],
    }


def list_cpus(page: int, per_page: int):
    return CpuChip.query.order_by(CpuChip.cpu_score.desc().nullslast(), CpuChip.id.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False,
    )


def get_cpu_by_slug(slug: str) -> CpuChip | None:
    return CpuChip.query.filter_by(slug=slug).first()
