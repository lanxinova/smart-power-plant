"""Run inside the portal container, after all backends have started."""
import asyncio
import json
import os
from pathlib import Path
from portal.catalog import MODULES, snapshot


async def main():
    services = json.loads(Path(os.environ["PLANT_CONFIG"]).read_text("utf8"))["services"]
    results = await asyncio.gather(*(snapshot(k, services[k]) for k in MODULES), return_exceptions=True)
    failures = []
    for key, result in zip(MODULES, results, strict=True):
        if isinstance(result, Exception):
            failures.append((key, type(result).__name__))
        else:
            print(key, "OK", len(result))
    if failures:
        raise SystemExit(f"Failed module checks: {failures}")


if __name__ == "__main__":
    asyncio.run(main())
