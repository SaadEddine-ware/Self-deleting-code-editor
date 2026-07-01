"""Command-line interface for decay-editor."""

from __future__ import annotations

import argparse
import glob
import sys

try:
    import curses
except ImportError:
    curses = None  # type: ignore

from decay_editor import __version__
from decay_editor.editor import DECAY_SPEEDS, run_editor


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the `decay-editor` CLI command."""
    if not curses:
        print("[!] curses required (not available on Windows)")
        return 1

    parser = argparse.ArgumentParser(
        prog="decay-editor",
        description="Self-deleting code editor — type code before it gets eaten",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Controls:
  Type      Insert characters
  Tab       Insert 4 spaces
  Enter     Newline
  Backspace Delete last char
  Ctrl+U    Clear buffer
  Ctrl+S    Save buffer to file
  Ctrl+T    Toggle pause
  Ctrl+Q    Quit
""",
    )
    parser.add_argument(
        "--speed", choices=list(DECAY_SPEEDS.keys()), default="normal",
        help="Decay speed (default: normal)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    args = parser.parse_args(argv)

    try:
        max_chars, saved = curses.wrapper(lambda stdscr: run_editor(stdscr, args.speed))
    except KeyboardInterrupt:
        max_chars, saved = 0, 0

    print(f"\n  Done. Max buffer: {max_chars} chars, Saved fragments: {saved}")
    if saved > 0:
        print("  Saved fragments:")
        for f in sorted(glob.glob("code_fragment_*.txt")):
            with open(f, "r", encoding="utf-8", errors="ignore") as fh:
                sz = len(fh.read())
            print(f"    {f} ({sz} bytes)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
