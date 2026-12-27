"""Compatibility entry point for seeding the bundled EngiMind demo corpus."""

import sys

from engimind.cli import main as cli_main


def main() -> None:
    sys.argv = ["engimind", "seed-demo"]
    cli_main()


if __name__ == "__main__":
    main()
