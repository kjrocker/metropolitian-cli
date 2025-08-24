#!/usr/bin/env python3
"""
Metropolitan Museum CLI Tool

Main entry point for the met-cli tool providing comprehensive interface
for chunking, querying, and manipulating the Metropolitan Museum of Art's
open access dataset.
"""

import sys
from src.core.cli import CliManager


def main():
    """Main entry point for the CLI application."""
    cli_manager = CliManager()
    try:
        exit_code = cli_manager.run(sys.argv[1:])
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
