"""PyInstaller entry point for the CashPilot host agent (app/host_agent.py)."""

import sys

from app.host_agent import main

if __name__ == "__main__":
    sys.exit(main())
