import subprocess
import sys

import riffinery
from riffinery.cli import main


def test_import_exposes_version():
    assert isinstance(riffinery.__version__, str) and riffinery.__version__


def test_main_without_args_returns_zero(capsys):
    assert main([]) == 0
    assert "usage: riffinery" in capsys.readouterr().out


def test_module_help_exits_zero():
    result = subprocess.run(
        [sys.executable, "-m", "riffinery", "--help"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    assert "usage: riffinery" in result.stdout
