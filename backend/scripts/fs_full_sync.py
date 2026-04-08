from __future__ import annotations

from app.fs.full_sync import sync_configured_roots


def main() -> None:
    result = sync_configured_roots()
    print(result)


if __name__ == "__main__":
    main()

