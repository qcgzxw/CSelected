from __future__ import annotations

from pathlib import Path

import click

from app.services.importers import CatalogImportError, import_catalog


@click.command("import-catalog")
@click.argument("catalog_path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def import_catalog_command(catalog_path: Path) -> None:
    try:
        summary = import_catalog(catalog_path)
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
