"""factory.py: the profiles, the delegation summary and the release door."""

import importlib.util
import io
import json
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
SEATBELT = sys.platform == "darwin" and not os.environ.get("DF_SANDBOX")  # profiles don't nest


def load(path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(Path(path).stem, ROOT / path)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Tty(io.StringIO):
    def isatty(self) -> bool:
        return True


@pytest.fixture
def f(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    module = load("scripts/factory.py")
    monkeypatch.setattr(module, "HOME", tmp_path.resolve() / "user")
    monkeypatch.setattr(module, "FACTORY", tmp_path.resolve() / "df")
    monkeypatch.setattr(module, "VAULT", tmp_path.resolve() / "vault")
    monkeypatch.delenv("DF_SANDBOX", raising=False)
    monkeypatch.delenv("DF_WORKER_MODEL", raising=False)
    monkeypatch.setenv("HERDR_ENV", "1")
    monkeypatch.chdir(tmp_path)
    return module


@pytest.fixture
def mac(f: ModuleType, monkeypatch: pytest.MonkeyPatch) -> list[tuple[list[str], dict[str, str]]]:
    """Record exec calls instead of replacing the test process."""
    calls: list[tuple[list[str], dict[str, str]]] = []
    monkeypatch.setattr(f.sys, "platform", "darwin")
    monkeypatch.setattr(f.os, "execvpe", lambda _f, argv, env: calls.append((argv, env)))
    return calls


def test_cloud_starts_claude_sandboxed_without_herdr(
    f: ModuleType, mac: list[tuple[list[str], dict[str, str]]]
) -> None:
    assert f.main(["cloud", "--model", "haiku"]) == 0
    argv, env = mac[0]
    assert argv[0] == "sandbox-exec"
    assert argv[3:] == ["claude", "--no-chrome", "--model", "haiku"]
    assert str(f.VAULT) in argv[2]
    assert env["DF_SANDBOX"] == "cloud"
    assert "HERDR_ENV" not in env


def test_private_is_offline_local_and_without_shell(
    f: ModuleType, mac: list[tuple[list[str], dict[str, str]]]
) -> None:
    f.VAULT.mkdir()
    f.main(["private"])
    argv, env = mac[0]
    assert "(deny network*)" in argv[2]
    assert argv[argv.index("--tools") + 1] == "read,write,edit,grep,find,ls"
    assert env["PI_CODING_AGENT_DIR"] == str(f.FACTORY / "private")
    with pytest.raises(SystemExit, match="cloud model"):
        f.main(["private", "--model", "gpt-oss:120b-cloud"])


def test_run_wraps_any_command(f: ModuleType, mac: list[tuple[list[str], dict[str, str]]]) -> None:
    f.main(["run", "--", "python", "-m", "app"])
    assert mac[0][0][3:] == ["python", "-m", "app"]
    with pytest.raises(SystemExit, match="usage"):
        f.main(["run"])


def test_private_paths_are_hidden_from_cloud(f: ModuleType, tmp_path: Path) -> None:
    f.FACTORY.mkdir()
    (f.FACTORY / "private-paths").write_text(f"# comment\n{tmp_path}/tax\n")
    assert f.private_paths() == [f.VAULT, tmp_path / "tax"]
    assert str((tmp_path / "tax").resolve()) in f.cloud_profile(tmp_path)


def test_other_systems_are_refused(f: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(f.sys, "platform", "linux")
    with pytest.raises(SystemExit, match="macOS"):
        f.sandbox("p", ["true"])


@pytest.mark.parametrize("command", [["cloud"], ["install"], ["doctor"], ["cockpit"]])
def test_owner_commands_refuse_inside_the_sandbox(
    f: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[str]
) -> None:
    monkeypatch.setenv("DF_SANDBOX", "cloud")
    with pytest.raises(SystemExit):
        f.main(command)


def test_describe_keeps_one_line_per_action(f: ModuleType) -> None:
    start = {"type": "tool_execution_start", "toolName": "edit", "args": {"path": "a.py"}}
    assert f.describe(start) == "  → edit a.py"
    end: dict[str, Any] = {"type": "message_end", "message": {"role": "assistant"}}
    end["message"]["content"] = [{"type": "text", "text": "done"}]
    assert f.describe(end) == "done"
    end["message"]["errorMessage"] = "model not found"
    assert f.describe(end) == "  ! model not found"
    assert f.describe({"type": "message_end", "message": {"role": "user"}}) is None
    assert f.describe({"type": "agent_start"}) is None


def fake_pi(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int) -> None:
    event = {"type": "tool_execution_start", "toolName": "bash", "args": {"command": "ls"}}
    script = tmp_path / "bin/pi"
    script.parent.mkdir()
    script.write_text(f"#!/bin/sh\necho '{json.dumps(event)}'\necho warning\nexit {code}\n")
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{script.parent}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("DF_SANDBOX", "cloud")  # run pi directly, no nested profile


@pytest.mark.parametrize(
    ("verify", "code", "verdict", "exit_code"),
    [("true", 0, "PASS", 0), ("echo boom; false", 0, "FAIL", 1), (None, 3, "FAIL", 1)],
)
def test_work_prints_a_short_summary(
    f: ModuleType,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    verify: str | None,
    code: int,
    verdict: str,
    exit_code: int,
) -> None:
    fake_pi(tmp_path, monkeypatch, code)
    (tmp_path / "t.md").write_text("do it")
    extra = ["--verify", verify] if verify else []
    assert f.main(["work", "code", "t.md", *extra]) == exit_code
    out = capsys.readouterr().out
    assert out.startswith(f"{verdict} code t.md (ollama/df-local")
    assert len(out.splitlines()) < 45
    assert "→ bash ls\nwarning" in (tmp_path / ".factory/logs/latest.log").read_text()


def test_work_needs_a_task_file(f: ModuleType) -> None:
    with pytest.raises(SystemExit, match="no task file"):
        f.main(["work", "code", "missing.md"])


def test_worker_outside_a_session_gets_the_cloud_profile(
    f: ModuleType, mac: list[tuple[list[str], dict[str, str]]]
) -> None:
    assert f.worker_command("test", "x", "ollama/df-local")[:2] == ["sandbox-exec", "-p"]


def outbox(f: ModuleType, monkeypatch: pytest.MonkeyPatch, answer: str) -> None:
    (f.VAULT / "outbox").mkdir(parents=True)
    (f.VAULT / "outbox/total.txt").write_text("42")
    monkeypatch.setattr(f.sys, "stdin", Tty(answer + "\n"))


@pytest.mark.parametrize(("answer", "released"), [("release", True), ("y", False)])
def test_release_needs_the_word(
    f: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, answer: str, released: bool
) -> None:
    outbox(f, monkeypatch, answer)
    assert f.main(["release", "total.txt"]) == (0 if released else 1)
    assert (tmp_path / "inbox/total.txt").exists() is released


def test_release_stays_inside_the_outbox_and_needs_a_terminal(
    f: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    outbox(f, monkeypatch, "release")
    (f.VAULT / "secret.txt").write_text("x")
    with pytest.raises(SystemExit, match="not a file"):
        f.main(["release", "../secret.txt"])
    monkeypatch.setattr(f.sys, "stdin", io.StringIO("release\n"))
    with pytest.raises(SystemExit, match="normal terminal"):
        f.main(["release", "total.txt"])


def done(code: int = 0, out: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess([], code, out, "nope")


def test_cockpit_builds_three_labelled_panes(
    f: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []

    def fake(argv: list[str], **_kw: object) -> subprocess.CompletedProcess[str]:
        calls.append(argv[1:])
        key = "root_pane" if argv[1] == "workspace" else "pane"
        return done(out=json.dumps({"result": {key: {"pane_id": f"p{len(calls)}"}}}))

    monkeypatch.setattr(f.subprocess, "run", fake)
    assert f.main(["cockpit"]) == 0
    assert [c[3] for c in calls if c[1] == "rename"] == ["architect ☁", "private 🔒", "workers"]
    monkeypatch.setattr(f.subprocess, "run", lambda *_a, **_k: done(1))
    with pytest.raises(SystemExit, match="nope"):
        f.main(["cockpit"])


def test_install_writes_everything_outside_the_repo(
    f: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(f.subprocess, "run", lambda argv, **_k: calls.append(argv) or done())
    monkeypatch.delenv("DF_HOME", raising=False)
    assert f.main(["install", "--base", "gemma4:12b"]) == 0
    assert calls[0][:3] == ["ollama", "create", "df-local"]
    assert "FROM gemma4:12b\n" in (f.FACTORY / "Modelfile").read_text()
    assert (f.HOME / ".local/bin/factory").resolve() == (f.FACTORY / "bin/factory").resolve()
    assert os.access(f.FACTORY / "bin/factory", os.X_OK)
    assert (f.VAULT / ".canary").is_file()
    assert "localhost:11434" in (f.FACTORY / "private/models.json").read_text()


def test_doctor_reports_a_broken_boundary(
    f: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    mac: list[tuple[list[str], dict[str, str]]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(f.subprocess, "run", lambda *_a, **_k: done(0))  # nothing is blocked
    assert f.main(["doctor"]) == 1
    assert "FAIL cloud cannot read the vault" in capsys.readouterr().out


def test_guard_blocks_only_a_readable_vault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    guard = load(".claude/hooks/sandbox_guard.py")
    monkeypatch.setenv("DF_VAULT", str(tmp_path))
    monkeypatch.delenv("DF_ALLOW_UNSANDBOXED", raising=False)
    assert guard.main() == 0
    (tmp_path / ".canary").write_text("x")
    assert guard.main() == 2
    monkeypatch.setenv("DF_ALLOW_UNSANDBOXED", "1")
    assert guard.main() == 0


@pytest.mark.skipif(not SEATBELT, reason="needs macOS outside a sandbox")
def test_the_real_boundary(f: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(f, "VAULT", tmp_path.resolve() / "parent/vault")
    f.VAULT.mkdir(parents=True)
    (f.FACTORY / "bin").mkdir(parents=True)
    (f.VAULT / "secret").write_text("s")

    def runs(profile: str, *command: str) -> bool:
        return (
            subprocess.run(f.sandbox(profile, list(command)), capture_output=True).returncode == 0
        )

    cloud, private = f.cloud_profile(tmp_path), f.private_profile()
    secret, read = str(f.VAULT / "secret"), "import sys; open(sys.argv[1]).read()"
    assert not runs(cloud, "cat", secret)
    assert not runs(cloud, sys.executable, "-c", read, secret)
    assert not runs(cloud, "rm", secret)
    assert not runs(cloud, "ln", secret, str(tmp_path / "hard"))
    assert not runs(cloud, "mv", str(f.VAULT.parent), str(tmp_path / "moved"))
    assert not runs(cloud, "mv", str(f.FACTORY), str(tmp_path / "fake"))
    assert runs(cloud, "touch", str(tmp_path / "ok"))
    assert runs(cloud, "touch", str(f.VAULT.parent / "neighbour"))
    assert runs(private, "cat", secret)
    assert runs(private, "touch", str(f.VAULT / "note"))
    assert not runs(private, "touch", str(tmp_path / "leak"))
    listen = "import socket; socket.create_server(('127.0.0.1', {}))"
    assert runs(private, sys.executable, "-c", listen.format(f.APP_PORT))
    assert not runs(private, sys.executable, "-c", listen.format(0))
