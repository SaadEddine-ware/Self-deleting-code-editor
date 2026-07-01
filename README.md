# Self-Deleting Code Editor

**Terminal-based code editor where characters decay from the left as you type. Finish your code before it gets eaten.**

## What It Does

This is a terminal-based code editor with a twist: characters disappear from the left side of the screen as you type. The longer your code, the faster it decays. You must finish your code before it gets eaten.

It's a game-like coding experience that forces you to think fast and type efficiently.

## Why Use It?

- **Fun** — it's a game, not just an editor
- **Speed training** — forces you to type faster
- **Creativity** — constraints breed creativity
- **Focus** — no time to overthink, just code
- **Party trick** — impress friends with your typing speed

## How It Works

1. **Type code** — characters appear in the buffer
2. **Decay accumulates** — based on buffer size and time
3. **Characters disappear** — from the left side
4. **Red = danger** — characters about to vanish are red
5. **Green = safe** — recent characters are green
6. **Save fragments** — Ctrl+S saves what you have before it vanishes

The decay rate increases as you type more characters — the longer your code, the faster it disappears.

## Installation

```bash
pip install decay-editor
```

## Quick Start

```bash
# Default mode
decay-editor

# Slow decay (good for learning)
decay-editor --speed slow

# Maximum chaos
decay-editor --speed insane
```

## Controls

| Key | Action |
|-----|--------|
| Type | Insert characters |
| Tab | Insert 4 spaces |
| Enter | Newline |
| Backspace | Delete last char |
| Ctrl+U | Clear buffer |
| Ctrl+S | Save buffer to file |
| Ctrl+T | Toggle pause |
| Ctrl+Q | Quit |

## Decay Speeds

| Speed | Base Delay | Decay/Char | Description |
|-------|-----------|------------|-------------|
| `slow` | 0.8s | 0.02 | Gentle decay, good for learning |
| `normal` | 0.5s | 0.04 | Default balanced mode |
| `fast` | 0.25s | 0.08 | Challenging |
| `insane` | 0.1s | 0.15 | Maximum chaos |

The decay formula is:
```
decay_rate = base_delay + buffer_size × decay_per_char
```

So a 100-character buffer in "normal" mode decays at:
```
0.5 + 100 × 0.04 = 4.5 characters/second
```

## How to Play

1. **Start typing** — code appears on screen
2. **Watch the decay bar** — at the bottom, shows how close you are to losing characters
3. **Type fast** — new characters reset the decay timer
4. **Save often** — Ctrl+S saves your progress
5. **Pause if needed** — Ctrl+T pauses decay

### Tips
- Start with `--speed slow` to learn the mechanics
- Use short, focused functions
- Save frequently with Ctrl+S
- The pause button (Ctrl+T) is your friend

## Visual Indicators

- **Green characters** — safe, recently typed
- **Red characters** — about to disappear
- **Decay bar** — shows overall decay percentage
- **Buffer count** — shows current buffer size
- **Max chars** — highest buffer size reached

## Saving Fragments

Press Ctrl+S to save the current buffer to a file:
```
code_fragment_20240115_143022.txt
```

Files are saved with timestamps so you can recover your work.

## Python API

```python
from decay_editor.editor import run_editor, apply_decay, DECAY_SPEEDS

# Apply decay to a buffer
buffer = list("hello world")
new_buffer, accumulator = apply_decay(buffer, 0.0, 0.5, 0.04, paused=False)

# Available speeds
print(DECAY_SPEEDS)
# {'slow': (0.8, 0.02), 'normal': (0.5, 0.04), ...}
```

## Architecture

```
src/decay_editor/
  __init__.py    Version info
  editor.py      Core editor logic (decay, rendering, input)
  cli.py         CLI entry point
tests/
  test_editor.py   Editor logic tests
  test_cli.py      CLI tests
```

## Requirements

- Python 3.9+
- curses (Unix/macOS — not available on Windows)

## License

GPLv3
