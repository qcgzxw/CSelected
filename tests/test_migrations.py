from pathlib import Path

from alembic import command
from alembic.config import Config


def test_alembic_upgrade_head_on_sqlite_file(tmp_path):
    db_path = tmp_path / "migration_test.db"
    alembic_ini = Path(__file__).resolve().parents[1] / "alembic.ini"

    config = Config(str(alembic_ini))
    config.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "migrations"))
    config.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")

    command.upgrade(config, "head")

    assert db_path.exists()
