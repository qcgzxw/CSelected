from __future__ import annotations

import click
from pathlib import Path

from app.services.importers import CatalogImportError, import_catalog


@click.command("import-catalog")
@click.argument("path", type=click.Path(exists=True))
def import_catalog_command(path: str):
    """Import catalog data from a CSV or JSON file."""
    try:
        summary = import_catalog(path)
    except CatalogImportError as exc:
        raise click.ClickException(str(exc)) from exc

    click.echo(
        "imported catalog: "
        f"{summary['brands']} brands, "
        f"{summary['cpus']} cpus, "
        f"{summary['routers']} routers, "
        f"{summary['router_prices']} prices, "
        f"{summary['router_highlights']} highlights"
    )


@click.command("import-catalog-dir")
@click.argument("directory", type=click.Path(exists=True))
def import_catalog_dir_command(directory: str):
    """Import catalog data from multiple CSV files in a directory.

    Expected files:
    - brands.csv
    - cpus.csv
    - routers.csv
    - router_prices.csv
    - router_highlights.csv
    """
    dir_path = Path(directory)

    # Import in order respecting foreign key constraints
    import_order = [
        ("brands.csv", "brands"),
        ("cpus.csv", "cpus"),
        ("routers.csv", "routers"),
        ("router_prices.csv", "router_prices"),
        ("router_highlights.csv", "router_highlights"),
    ]

    total_summary = {
        "brands": 0,
        "cpus": 0,
        "routers": 0,
        "router_prices": 0,
        "router_highlights": 0,
    }

    for filename, entity_type in import_order:
        file_path = dir_path / filename
        if file_path.exists():
            click.echo(f"Importing {filename}...")
            try:
                summary = import_catalog(file_path)
                total_summary[entity_type] = summary[entity_type]
            except CatalogImportError as exc:
                raise click.ClickException(f"Failed to import {filename}: {exc}") from exc
        else:
            click.echo(f"Skipping {filename} (not found)")

    click.echo(
        "\nImport complete: "
        f"{total_summary['brands']} brands, "
        f"{total_summary['cpus']} cpus, "
        f"{total_summary['routers']} routers, "
        f"{total_summary['router_prices']} prices, "
        f"{total_summary['router_highlights']} highlights"
    )