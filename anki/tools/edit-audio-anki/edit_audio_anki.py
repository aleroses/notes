#!/usr/bin/env python3
"""Entry point for edit-audio-anki."""

from translate_audios import main

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        import sys

        print("\nCancelado.", file=sys.stderr)
        raise SystemExit(130)
