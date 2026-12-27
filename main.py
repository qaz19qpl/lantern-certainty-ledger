#!/usr/bin/env python3
"""Sandbox entrypoint for the Lantern Certainty Ledger entry.

The make.fun sandbox mounts this repository at /bot and scores the
PREDICTED.json bind file this program copies to /output.  Nothing else
the sandbox program writes is scored, so this file does exactly one
deterministic thing: copy the bind file byte for byte, then exit.
"""

import os
import sys

SOURCE = "/bot/PREDICTED.json"
DESTINATION = "/output/PREDICTED.json"


def main() -> int:
    if not os.path.isfile(SOURCE):
        print("missing bind file:", SOURCE, file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    with open(SOURCE, "rb") as handle:
        payload = handle.read()
    with open(DESTINATION, "wb") as handle:
        handle.write(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
