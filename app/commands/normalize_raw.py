from __future__ import annotations

import click

from app.services.normalize.normalize_router_records import normalize_raw_router_record


@click.command("normalize-raw-router-record")
@click.argument("raw_record_id", type=int)
def normalize_raw_command(raw_record_id: int):
    normalize_raw_router_record(raw_record_id)
    click.echo(f"normalized raw router record {raw_record_id}")
