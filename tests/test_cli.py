"""Tests for the CLI entry point."""

from __future__ import annotations

import subprocess
import sys

import pytest


@pytest.fixture
def cmd():
    return [sys.executable, "-m", "decay_editor.cli"]


class TestCli:
    def test_help(self, cmd):
        result = subprocess.run(cmd + ["--help"], capture_output=True, text=True)
        assert result.returncode == 0
        assert "Self-deleting" in result.stdout or "decay" in result.stdout.lower()

    def test_version(self, cmd):
        result = subprocess.run(cmd + ["--version"], capture_output=True, text=True)
        assert result.returncode == 0
        assert "1.0.0" in result.stdout

    def test_speed_choices(self, cmd):
        result = subprocess.run(cmd + ["--help"], capture_output=True, text=True)
        assert "slow" in result.stdout
        assert "normal" in result.stdout
        assert "fast" in result.stdout
        assert "insane" in result.stdout
