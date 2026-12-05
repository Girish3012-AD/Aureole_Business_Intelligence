"""Package execution entrypoint (`python -m scripts.ingestion ...`)."""

from .gatekeeper_cli import main

if __name__ == "__main__":
    raise SystemExit(main())
