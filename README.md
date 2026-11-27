<p align="center">
  <img src="./assets/self-deleting-code-editor-banner.svg" alt="Self-Deleting Code Editor: a curses editor where characters decay from the left while you type" width="100%">
</p>

<p align="center">
  <strong>Type fast. Your code disappears from the left while you write it.</strong>
</p>

<p align="center">
  <img alt="Version 1.0.0" src="https://img.shields.io/badge/version-v1.0.0-ff5f57?style=for-the-badge&labelColor=0d1117">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-28c840?style=for-the-badge&labelColor=0d1117">
  <img alt="Unix and macOS with curses" src="https://img.shields.io/badge/platform-unix%20%7C%20macos-febc2e?style=for-the-badge&labelColor=0d1117">
  <img alt="License GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-ff2e88?style=for-the-badge&labelColor=0d1117">
  <img alt="Experimental" src="https://img.shields.io/badge/status-experimental-8b949e?style=for-the-badge&labelColor=0d1117">
</p>

<p align="center">
  <a href="#overview">Overview</a> •
  <a href="#what-it-does">What it does</a> •
  <a href="#install">Install</a> •
  <a href="#controls">Controls</a> •
  <a href="#decay-speeds">Decay speeds</a> •
  <a href="#behavior-notes">Behavior notes</a> •
  <a href="#troubleshooting">Troubleshooting</a> •
  <a href="#development">Development</a>
</p>

---

## Overview

**Self-Deleting Code Editor** is a terminal editor with a countdown built into the buffer. As you type, characters are removed from the left side of the screen. Longer buffers decay faster, so you have to write compact code and save fragments before they vanish.

It is a small game and typing exercise, not a replacement for a real editor. The interface uses Python's `curses` module.

<p align="center">
  <img src="./assets/self-deleting-code-editor-demo.svg" alt="Curses-style editor demo with a shrinking buffer, decay bar, and saved fragment counter" width="900">
</p>

<details>
<summary><strong>Text transcript</strong></summary>

```text
$ decay-editor --speed slow
  Buffer: 38 chars  Decay: 412ms  Saved: 0  Max: 42  Paused: N
  def solve(items):
      return [x for x in items if x]
  Decay: [############----------] 53%
```

</details>

## What it does

- **Left-side decay** - characters are dropped from the start of the buffer as time passes.
- **Speed scaling** - decay accumulates faster as the buffer grows.
- **Visual warning** - recently typed characters are green; characters near the decay point are red.
- **Decay bar** - the footer shows how close the accumulator is to removing another character.
- **Fragments** - Ctrl+S writes the current buffer to a timestamped text file in the working directory.
- **Pause control** - Ctrl+T freezes decay while you think.

## Why use it

- **Speed training** - practice typing without stopping to polish every line.
- **Focus** - a short loop of type, save, and finish.
- **Experiment** - a compact example of a curses input/render loop.
- **Party trick** - a coding game with a simple, visible rule.

## Install

### Requirements

| Requirement | Details |
|---|---|
| Python | 3.9+ (`requires-python` in `pyproject.toml`) |
| Terminal | `curses`, available on Unix and macOS; the CLI exits with a message on Windows |
| Package index | Not currently published on PyPI; install from source |

### From source

```bash
git clone https://github.com/SaadEddine-ware/Self-deleting-code-editor.git
cd Self-deleting-code-editor
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
decay-editor --version
```

## Quick start

```bash
decay-editor                # normal speed
decay-editor --speed slow   # gentle decay while learning
decay-editor --speed fast   # challenging
decay-editor --speed insane # maximum chaos
```

Use a terminal with a reasonable size, start typing, and press Ctrl+S early to keep a copy of your work.

## Controls

| Key | Action |
|---|---|
| Printable keys | Insert characters |
| Tab | Insert four spaces |
| Enter | Insert a newline |
| Backspace | Delete the last character |
| Ctrl+U | Clear the buffer |
| Ctrl+S | Save the current buffer to a fragment file |
| Ctrl+T | Toggle pause |
| Ctrl+Q | Quit |

## Decay speeds

| Speed | Base delay | Decay per character | Description |
|---|---:|---:|---|
| `slow` | 0.8 | 0.02 | Gentle, good for learning |
| `normal` | 0.5 | 0.04 | Default balanced mode |
| `fast` | 0.25 | 0.08 | Challenging |
| `insane` | 0.1 | 0.15 | Maximum chaos |

On each editor tick (the input timeout is 100 ms), the accumulator grows by `0.05 * (base_delay + buffer_size * decay_per_char)`. Every whole point accumulated removes one character from the left of the buffer.

## Behavior notes

- Pausing with Ctrl+T stops accumulation entirely; unpausing resumes from the same accumulator value.
- Typing does not reset the decay accumulator. Saving and pausing are the ways to protect work.
- The stats line reports buffer size, decay in milliseconds, saved fragment count, maximum buffer size reached, and pause state.
- Fragments are named `code_fragment_YYYYMMDD_HHMMSS.txt` and written to the current working directory. Empty buffers are not saved.
- On exit, the CLI prints the maximum buffer size and lists fragment files found in the current directory. Write failures are ignored by the save helper.
- Rendering guards against small terminals by catching `curses.error`, but a larger window makes the bar and buffer easier to read.

### Python API

```python
from decay_editor.editor import apply_decay, DECAY_SPEEDS

buffer = list("hello world")
base_delay, decay_per_char = DECAY_SPEEDS["normal"]
new_buffer, accumulator = apply_decay(buffer, 0.0, base_delay, decay_per_char, paused=False)
```

## Troubleshooting

<details>
<summary><strong>The CLI says curses is required</strong></summary>

`decay-editor` checks for `curses` at startup and returns exit code 1 when it is missing. Use Unix or macOS with Python's standard-library `curses`; Windows is not supported.

</details>

<details>
<summary><strong>I cannot find my saved fragment</strong></summary>

Look in the directory where you launched the editor for `code_fragment_*.txt`. The CLI lists those files when it exits. An empty buffer is not written.

</details>

<details>
<summary><strong>Decay is too aggressive</strong></summary>

Restart with `--speed slow`, or press Ctrl+T to pause while you plan. Decay scales with buffer length, so shorter functions survive longer.

</details>

<details>
<summary><strong>The screen looks clipped</strong></summary>

Resize the terminal. The renderer truncates lines to the available width and height and ignores curses drawing errors instead of resizing itself.

</details>

## Development

```bash
git clone https://github.com/SaadEddine-ware/Self-deleting-code-editor.git
cd Self-deleting-code-editor
python -m pip install -e .
python -m pytest tests -q
```

Tests cover the decay/input helpers and CLI behavior. There is no CI workflow in this repository.

## License

GPL-3.0-or-later as declared in `pyproject.toml`. No LICENSE file is present in the repository; check the project metadata before reuse.
