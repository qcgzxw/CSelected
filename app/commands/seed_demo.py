from __future__ import annotations

import click

from app.seeds.demo_data import seed_demo_data


@click.command("seed-demo")
@click.option("--reset", is_flag=True, help="Drop and recreate all tables before seeding.")
def seed_demo_command(reset: bool):
    summary = seed_demo_data(reset=reset)
    click.echo(
        "seeded demo data: "
        f"{summary['brands']} brands, "
        f"{summary['cpus']} cpus, "
        f"{summary['routers']} routers, "
        f"{summary['router_prices']} prices, "
        f"{summary['router_highlights']} highlights"
    )
