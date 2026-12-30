# -*- coding: utf-8 -*-

"""The MOPAC MDI engine runs with the conda SEAMM's local executor would use:
CONDA_EXE first (on clusters SEAMM's staging wrapper, which unpacks an
environment kept as an archive onto the node), else the ini's conda. xtb-step's
twin of this launch failed on ARC with an archive-only environment (SEAMM job
6088, 2026-11-26).

And with the Python of the environment that conda activates, whichever that is: the
engine on ARC ran in the unpacked environment but with the Python, and so the MOPAC, of
an older environment of the same name on the shared file system (2026-12-30)."""

import importlib.resources
import os
import subprocess

import pytest

from mopac_step import MOPACStep

CONFIG = {
    "installation": "conda",
    "conda": "/apps/miniforge/bin/conda",
    "conda-environment": "seamm-mopac",
    "mdi_script": "mopac_mdi.py",
}


def _argv(monkeypatch, config):
    monkeypatch.setattr(
        MOPACStep,
        "get_executor_config",
        classmethod(lambda cls, executor, options: dict(config)),
    )
    return MOPACStep.get_mdi_engine_command(None, {}, method="PM7", port=1234)


def test_conda_exe_wins(monkeypatch):
    monkeypatch.setenv("CONDA_EXE", "/projects/seamm/SEAMM/bin/seamm-conda")
    assert _argv(monkeypatch, CONFIG)[:5] == [
        "/projects/seamm/SEAMM/bin/seamm-conda",
        "run",
        "--live-stream",
        "-n",
        "seamm-mopac",
    ]


def test_the_ini_conda_without_conda_exe(monkeypatch):
    monkeypatch.delenv("CONDA_EXE", raising=False)
    assert _argv(monkeypatch, CONFIG)[0] == "/apps/miniforge/bin/conda"
    config = {k: v for k, v in CONFIG.items() if k != "conda"}
    assert _argv(monkeypatch, config)[0] == "conda"


def _script(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n" + text)
    path.chmod(0o755)
    return path


@pytest.fixture()
def staging_conda(tmp_path):
    """A conda that runs the command in an environment unpacked on the node, while
    'env list' knows only the shared one; each environment's python says which it is.
    """
    for name in ("shared", "node"):
        _script(
            tmp_path / name / "envs" / "seamm-mopac" / "bin" / "python",
            f'echo {name}; for a in "$@"; do echo "[$a]"; done\n',
        )
    shared = tmp_path / "shared" / "envs" / "seamm-mopac"
    return _script(
        tmp_path / "seamm-conda",
        f"""\
if [ "$1" = env ]; then echo '{{"envs": ["{shared}"]}}'; exit; fi
shift 4  # run --live-stream -n seamm-mopac
export CONDA_PREFIX="{tmp_path}/node/envs/seamm-mopac"
exec "$@"
""",
    )


def test_the_python_of_the_environment_that_runs(monkeypatch, tmp_path, staging_conda):
    """Not of another of that name, nor the python first on the PATH."""
    _script(tmp_path / "venv" / "bin" / "python", "echo venv\n")
    monkeypatch.setenv(
        "PATH", f"{tmp_path / 'venv' / 'bin'}{os.pathsep}{os.environ['PATH']}"
    )
    monkeypatch.setenv("CONDA_EXE", str(staging_conda))
    argv = _argv(monkeypatch, CONFIG)
    result = subprocess.run(argv, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    python, *arguments = result.stdout.splitlines()
    assert python == "node"
    # All the engine's arguments, those with spaces in one piece
    i = argv.index("mopac_mdi.py")
    assert arguments == [f"[{a}]" for a in argv[i:]]
    assert "-role ENGINE" in arguments[2]


def test_the_environment_limits_pint():
    """The unit conversions of seamm_util, which the engine uses, recurse without end
    with pint 0.26, and seamm-util on conda-forge does not limit pint (2026-12-30)."""
    data = importlib.resources.files("mopac_step") / "data" / "seamm-mopac.yml"
    dependencies = [
        line.strip(" -") for line in data.read_text().splitlines() if "- " in line
    ]
    assert "seamm-util" in dependencies
    assert "pint<0.26" in dependencies
