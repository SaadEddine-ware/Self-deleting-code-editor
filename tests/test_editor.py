"""Tests for the editor logic."""

from __future__ import annotations

from decay_editor.editor import apply_decay, save_fragment, handle_input, DECAY_SPEEDS


class TestApplyDecay:
    def test_no_decay_when_paused(self):
        buf = list("hello")
        result, acc = apply_decay(buf, 1.0, 0.5, 0.04, paused=True)
        assert "".join(result) == "hello"

    def test_decay_removes_chars(self):
        buf = list("hello world")
        result, acc = apply_decay(buf, 5.0, 0.5, 0.04, paused=False)
        assert len(result) < len("hello world")

    def test_decay_accumulates(self):
        buf = list("test")
        _, acc1 = apply_decay(buf, 0.0, 0.5, 0.04, paused=False)
        _, acc2 = apply_decay(buf, acc1, 0.5, 0.04, paused=False)
        assert acc2 >= acc1

    def test_empty_buffer(self):
        result, acc = apply_decay([], 0.0, 0.5, 0.04, paused=False)
        assert result == []


class TestSaveFragment:
    def test_save_empty(self):
        count = save_fragment([], 0)
        assert count == 0

    def test_save_creates_file(self, tmp_path, monkeypatch):
        import os
        monkeypatch.chdir(tmp_path)
        count = save_fragment(list("hello world"), 0)
        assert count == 1
        files = list(tmp_path.glob("code_fragment_*.txt"))
        assert len(files) == 1
        content = files[0].read_text(encoding="utf-8")
        assert content == "hello world"

    def test_save_increments_count(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        c1 = save_fragment(list("first"), 0)
        c2 = save_fragment(list("second"), c1)
        assert c2 == 2


class TestHandleInput:
    def test_quit(self):
        _, running, action = handle_input(17, [], False)
        assert not running
        assert action == "quit"

    def test_save(self):
        buf, running, action = handle_input(19, list("code"), False)
        assert running
        assert action == "save"

    def test_pause(self):
        _, running, action = handle_input(20, [], False)
        assert running
        assert action == "pause"

    def test_tab(self):
        buf, _, _ = handle_input(9, [], False)
        assert buf == [" ", " ", " ", " "]

    def test_enter(self):
        buf, _, _ = handle_input(10, [], False)
        assert buf == ["\n"]

    def test_backspace(self):
        buf, _, _ = handle_input(127, list("abc"), False)
        assert buf == ["a", "b"]

    def test_backspace_empty(self):
        buf, _, _ = handle_input(127, [], False)
        assert buf == []

    def test_clear(self):
        buf, _, _ = handle_input(21, list("hello"), False)
        assert buf == []

    def test_printable_char(self):
        buf, _, _ = handle_input(ord("x"), [], False)
        assert buf == ["x"]

    def test_noop(self):
        buf, _, _ = handle_input(-1, list("test"), False)
        assert buf == ["t", "e", "s", "t"]


class TestDecaySpeeds:
    def test_all_speeds_have_two_values(self):
        for name, (base, per_char) in DECAY_SPEEDS.items():
            assert base > 0
            assert per_char > 0

    def test_slowest_to_fastest(self):
        speeds = list(DECAY_SPEEDS.values())
        # Slow should have lowest decay rate
        assert speeds[0][1] < speeds[-1][1]
