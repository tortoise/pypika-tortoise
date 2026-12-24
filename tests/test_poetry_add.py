import contextlib
import functools
import os
import platform
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest


def _run_shell(cmd: str, env: dict[str, str] | None = None) -> None:
    print(cmd)
    subprocess.run(shlex.split(cmd), env=env, check=True)


@pytest.mark.skipif(
    os.getenv("TORTOISE_TEST_POETRY_ADD", "").lower() not in ("1", "true", "yes", "on"),
    reason="Env 'TORTOISE_TEST_POETRY_ADD' is not true",
)
def test_added_by_poetry_v2(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    poetry = "poetry"
    if shutil.which(poetry) is None:
        poetry = "uvx " + poetry

    py = "{}.{}".format(*sys.version_info)
    lib = Path(__file__).resolve().parent.parent
    env = {**os.environ, "PYTHONUTF8": "1"}
    run_shell = functools.partial(_run_shell, env=env)
    workdir_cm: contextlib.AbstractContextManager[str]
    if platform.system() == "Windows" and lib.drive != tmp_path.drive:
        cache_dir = lib / ".pytest_cache"
        cache_dir.mkdir(exist_ok=True)
        workdir_cm = tempfile.TemporaryDirectory(dir=cache_dir)
    else:
        workdir_cm = contextlib.nullcontext(tmp_path.as_posix())
    with workdir_cm as work_dir, monkeypatch.context() as m:
        m.chdir(work_dir)
        print("--> cd", work_dir)
        package = "foo"
        run_shell(f"{poetry} new {package} --python=^{py}")

        m.chdir(package)
        print("--> cd", package)
        run_shell(f"{poetry} config --local virtualenvs.in-project true")
        run_shell(f"{poetry} env use {py}")
        run_shell(f"{poetry} add --lock {lib.as_posix()}")
        assert "pypika-tortoise" in Path("poetry.lock").read_text(encoding="utf-8")
