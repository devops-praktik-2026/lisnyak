"""Применение миграций из установленного пакета orders."""

import argparse
from pathlib import Path

from alembic import command
from alembic.config import Config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("direction", choices=("upgrade", "downgrade"))
    parser.add_argument("revision")
    args = parser.parse_args()
    config = Config()
    config.set_main_option("script_location", str(Path(__file__).parent / "migrations"))
    migrate = command.upgrade if args.direction == "upgrade" else command.downgrade
    migrate(config, args.revision)
