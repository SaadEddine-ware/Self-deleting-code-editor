"""Core editor logic — decay, rendering, input handling."""

from __future__ import annotations

import curses
import time
from pathlib import Path

DECAY_SPEEDS: dict[str, tuple[float, float]] = {
    "slow":   (0.8, 0.02),
    "normal": (0.5, 0.04),
    "fast":   (0.25, 0.08),
    "insane": (0.1, 0.15),
}

HEADER = """
  \u2554\u2550\u2550 SELF-DELETING CODE EDITOR \u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2557
  \u2551  Code decays from the left as you type.        \u2551
  \u2551  Keep typing or lose your work.                \u2551
  \u2551  Ctrl+S = save fragment   Ctrl+Q = quit        \u2551
  \u255a\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u255d
"""


def save_fragment(buffer: list[str], saved_count: int) -> int:
    """Save the current buffer to a file. Returns updated saved_count."""
    if not buffer:
        return saved_count
    ts = time.strftime("%Y%m%d_%H%M%S")
    fname = f"code_fragment_{ts}.txt"
    try:
        with open(fname, "w", encoding="utf-8") as f:
            f.write("".join(buffer))
        return saved_count + 1
    except OSError:
        return saved_count


def apply_decay(buffer: list[str], decay_accumulator: float, base_delay: float, decay_per_char: float, paused: bool) -> tuple[list[str], float]:
    """Apply decay to the buffer. Returns (new_buffer, new_accumulator)."""
    if paused:
        return buffer, decay_accumulator
    decay_accumulator += 0.05 * (base_delay + len(buffer) * decay_per_char)
    chars_to_remove = int(decay_accumulator)
    if chars_to_remove > 0:
        actual = min(chars_to_remove, len(buffer))
        if actual > 0:
            buffer = buffer[actual:]
        decay_accumulator -= chars_to_remove
    return buffer, decay_accumulator


def draw_editor(stdscr: curses.window, buffer: list[str], decay_accumulator: float,
                saved_count: int, max_chars: int, paused: bool) -> None:
    """Render the editor to the terminal."""
    stdscr.erase()
    h, w = stdscr.getmaxyx()

    for i, line in enumerate(HEADER.strip("\n").split("\n")):
        if i < h:
            try:
                stdscr.addstr(i, 0, line[: w - 1], curses.color_pair(4) if curses.has_colors() else 0)
            except curses.error:
                pass

    stats_y = HEADER.count("\n")
    buf_len = len(buffer)
    decay_ms = decay_accumulator * 1000
    color = curses.color_pair(1) if buf_len > 0 else (curses.color_pair(3) if curses.has_colors() else 0)
    try:
        stdscr.addstr(
            stats_y, 0,
            f"  Buffer: {buf_len:>4} chars  Decay: {decay_ms:>6.0f}ms  Saved: {saved_count:>3}  "
            f"Max: {max_chars:>4}  Paused: {'Y' if paused else 'N'}",
            color,
        )
    except curses.error:
        pass

    edit_y = stats_y + 1
    editor_h = h - edit_y - 1
    max_display = w * editor_h

    if buf_len > 0:
        decay_point = max(0, buf_len - int(decay_accumulator * (w / 2)))
        visible = buffer[-max_display:]
        start_idx = max(0, buf_len - len(visible))
        line_buf = "".join(visible)
        for i, ch in enumerate(line_buf):
            py = edit_y + i // w
            px = i % w
            if py >= h - 1:
                break
            actual_buf_idx = start_idx + i
            ch_color = curses.color_pair(2) if actual_buf_idx < decay_point else curses.color_pair(1)
            try:
                stdscr.addstr(py, px, ch, ch_color if curses.has_colors() else 0)
            except curses.error:
                pass

    cursor_idx = buf_len
    cursor_visible = cursor_idx - max(0, buf_len - max_display)
    try:
        stdscr.move(edit_y + cursor_visible // w, cursor_visible % w)
    except curses.error:
        pass

    footer_y = h - 1
    decay_pct = min(100, int(decay_accumulator * 100))
    bar_w = w - 10
    filled = int(bar_w * decay_pct / 100)
    bar = "\u2588" * filled + "\u2591" * (bar_w - filled)
    try:
        stdscr.addstr(
            footer_y, 0, f"  Decay: [{bar}] {decay_pct}%",
            curses.color_pair(2) if decay_pct > 60 and curses.has_colors() else 0,
        )
    except curses.error:
        pass

    stdscr.refresh()


def handle_input(key: int, buffer: list[str], paused: bool) -> tuple[list[str], bool, str]:
    """Handle a keypress. Returns (buffer, running, action)."""
    if key == -1:
        return buffer, True, ""
    if key == 17:  # Ctrl+Q
        return buffer, False, "quit"
    if key == 19:  # Ctrl+S
        return buffer, True, "save"
    if key == 20:  # Ctrl+T
        return buffer, True, "pause"
    if key == 9:  # Tab
        buffer.extend(list("    "))
        return buffer, True, ""
    if key == 10:  # Enter
        buffer.append("\n")
        return buffer, True, ""
    if key in (127, curses.KEY_BACKSPACE):
        if buffer:
            buffer.pop()
        return buffer, True, ""
    if key == 21:  # Ctrl+U
        buffer.clear()
        return buffer, True, ""
    if 32 <= key <= 126:
        buffer.append(chr(key))
        return buffer, True, ""
    return buffer, True, ""


def run_editor(stdscr: curses.window, speed: str = "normal") -> tuple[int, int]:
    """Main editor loop. Returns (max_chars, saved_count)."""
    curses.curs_set(1)
    curses.use_default_colors()
    stdscr.timeout(100)

    if curses.has_colors():
        curses.init_pair(1, curses.COLOR_GREEN, -1)
        curses.init_pair(2, curses.COLOR_RED, -1)
        curses.init_pair(3, curses.COLOR_YELLOW, -1)
        curses.init_pair(4, curses.COLOR_CYAN, -1)

    base_delay, decay_per_char = DECAY_SPEEDS[speed]
    buffer: list[str] = []
    last_char_time = time.time()
    decay_accumulator = 0.0
    saved_count = 0
    max_chars = 0
    running = True
    paused = False

    while running:
        now = time.time()
        dt = now - last_char_time
        last_char_time = now

        buffer, decay_accumulator = apply_decay(buffer, decay_accumulator, base_delay, decay_per_char, paused)

        max_chars = max(max_chars, len(buffer))
        draw_editor(stdscr, buffer, decay_accumulator, saved_count, max_chars, paused)

        key = stdscr.getch()
        buffer, running, action = handle_input(key, buffer, paused)

        if action == "quit":
            break
        elif action == "save":
            saved_count = save_fragment(buffer, saved_count)
        elif action == "pause":
            paused = not paused

    return max_chars, saved_count
