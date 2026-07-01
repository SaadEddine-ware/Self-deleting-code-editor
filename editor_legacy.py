#!/usr/bin/env python3
"""self-deleting code editor.

Type code in the terminal. Characters decay from the left as you type.
Finish your code before it gets eaten.

Usage:
  python3 editor.py                  Default mode
  python3 editor.py --speed slow     Slow decay
  python3 editor.py --speed insane   Max chaos
"""

import curses
import curses.ascii
import time
import sys
import argparse
import textwrap

DECAY_SPEEDS = {
    'slow':    (0.8,  0.02),
    'normal':  (0.5,  0.04),
    'fast':    (0.25, 0.08),
    'insane':  (0.1,  0.15),
}

HEADER = """
  ╔══ SELF-DELETING CODE EDITOR ═══════════════════╗
  ║  Code decays from the left as you type.        ║
  ║  Keep typing or lose your work.                ║
  ║  Ctrl+S = save fragment   Ctrl+Q = quit        ║
  ╚═════════════════════════════════════════════════╝
"""


def main(stdscr, speed='normal'):
    curses.curs_set(1)
    curses.use_default_colors()
    stdscr.timeout(100)

    if curses.has_colors():
        curses.init_pair(1, curses.COLOR_GREEN, -1)
        curses.init_pair(2, curses.COLOR_RED, -1)
        curses.init_pair(3, curses.COLOR_YELLOW, -1)
        curses.init_pair(4, curses.COLOR_CYAN, -1)

    base_delay, decay_per_char = DECAY_SPEEDS[speed]
    buffer = []
    last_char_time = time.time()
    decay_accumulator = 0.0
    saved_count = 0
    max_chars = 0
    running = True
    paused = False

    def draw():
        stdscr.erase()
        h, w = stdscr.getmaxyx()

        for i, line in enumerate(HEADER.strip('\n').split('\n')):
            if i < h:
                stdscr.addstr(i, 0, line[:w-1], curses.color_pair(4) if curses.has_colors() else 0)

        stats_y = HEADER.count('\n')
        buf_len = len(buffer)
        decay_ms = decay_accumulator * 1000
        color = curses.color_pair(1) if buf_len > 0 else curses.color_pair(3) if curses.has_colors() else 0
        stdscr.addstr(stats_y, 0, f"  Buffer: {buf_len:>4} chars  Decay: {decay_ms:>6.0f}ms  Saved: {saved_count:>3}  "
                      f"Max: {max_chars:>4}  Paused: {'Y' if paused else 'N'}", color)

        edit_y = stats_y + 1
        editor_h = h - edit_y - 1
        max_display = w * editor_h

        if buf_len > 0:
            decay_point = max(0, buf_len - int(decay_accumulator * (w / 2)))
            visible = buffer[-max_display:]
            start_idx = max(0, buf_len - len(visible))
            line_buf = ''.join(visible)
            for i, ch in enumerate(line_buf):
                py = edit_y + i // w
                px = i % w
                if py >= h - 1:
                    break
                actual_buf_idx = start_idx + i
                color = curses.color_pair(2) if actual_buf_idx < decay_point else curses.color_pair(1)
                try:
                    stdscr.addstr(py, px, ch, color if curses.has_colors() else 0)
                except curses.error:
                    pass

        cursor_idx = buf_len
        cursor_visible = cursor_idx - max(0, buf_len - max_display)
        try:
            stdscr.move(edit_y + cursor_visible // w, cursor_visible % w)
        except curses.error:
            pass

        # Footer
        footer_y = h - 1
        decay_pct = min(100, int(decay_accumulator * 100))
        bar_w = w - 10
        filled = int(bar_w * decay_pct / 100)
        bar = '█' * filled + '░' * (bar_w - filled)
        try:
            stdscr.addstr(footer_y, 0, f"  Decay: [{bar}] {decay_pct}%",
                          curses.color_pair(2) if decay_pct > 60 and curses.has_colors() else 0)
        except curses.error:
            pass

        stdscr.refresh()

    while running:
        now = time.time()
        dt = now - last_char_time
        last_char_time = now

        if not paused:
            decay_accumulator += dt * (base_delay + len(buffer) * decay_per_char)

        # Apply decay
        chars_to_remove = int(decay_accumulator)
        if chars_to_remove > 0 and not paused:
            actual = min(chars_to_remove, len(buffer))
            if actual > 0:
                buffer = buffer[actual:]
            decay_accumulator -= chars_to_remove

        max_chars = max(max_chars, len(buffer))
        draw()

        key = stdscr.getch()

        if key == -1:
            continue

        if key == 17:
            break

        if key == 19:
            if buffer:
                ts = time.strftime('%Y%m%d_%H%M%S')
                fname = f"code_fragment_{ts}.txt"
                try:
                    with open(fname, 'w') as f:
                        f.write(''.join(buffer))
                    saved_count += 1
                except OSError:
                    pass
            continue

        if key == 20:
            paused = not paused
            continue

        if key == 9:
            # Tab
            buffer.append('    ')
            continue

        if key == 10:
            buffer.append('\n')
            continue

        if key == 127 or key == curses.KEY_BACKSPACE:
            if buffer:
                buffer.pop()
            continue

        if key == 21:
            buffer.clear()
            continue

        if 32 <= key <= 126:
            buffer.append(chr(key))
            continue

    return max_chars, saved_count


def run():
    parser = argparse.ArgumentParser(description='Self-deleting code editor — type or lose it')
    parser.add_argument('--speed', choices=list(DECAY_SPEEDS.keys()), default='normal',
                        help='Decay speed (default: normal)')
    args = parser.parse_args()

    try:
        max_chars, saved = curses.wrapper(lambda stdscr: main(stdscr, args.speed))
    except KeyboardInterrupt:
        max_chars, saved = 0, 0

    print(f"\n  Done. Max buffer: {max_chars} chars, Saved fragments: {saved}")
    if saved > 0:
        print("  Saved fragments:")
        import glob
        for f in sorted(glob.glob('code_fragment_*.txt')):
            sz = len(open(f).read())
            print(f"    {f} ({sz} bytes)")


if __name__ == '__main__':
    run()
