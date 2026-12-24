"""propose_bot_change.sh against a real local remote and a stand-in gh."""
import os
from pathlib import Path
import subprocess

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "propose_bot_change.sh"
GH = """#!/bin/bash
echo "$*" >> "$STATE/calls"
case "$1 $2" in
  "pr list") cat "$STATE/number" 2>/dev/null || true ;;
  "pr create") echo 7 > "$STATE/number" ;;
esac
"""


@pytest.fixture
def run(tmp_path):
    (tmp_path / "bin").mkdir()
    gh = tmp_path / "bin" / "gh"
    gh.write_text(GH)
    gh.chmod(0o755)
    env = {**os.environ, "PATH": "{}:{}".format(gh.parent, os.environ["PATH"]), "STATE": str(tmp_path),
           "HOME": str(tmp_path), "GITHUB_WORKFLOW": "w", "GITHUB_SERVER_URL": "u", "GITHUB_REPOSITORY": "r",
           "GITHUB_RUN_ID": "1", **{"GIT_{}_{}".format(a, b): "t@t" for a in ("AUTHOR", "COMMITTER") for b in ("NAME", "EMAIL")}}

    def call(*command, cwd=tmp_path):
        return subprocess.run(command, cwd=str(cwd), env=env, capture_output=True, text=True)

    call("git", "init", "-q", "--bare", "-b", "main", "origin.git")
    call("bash", "-ec", "git init -qb main seed; cd seed; echo base > f; git add f; git commit -qm base; "
                        "git push -q ../origin.git main")
    call.root = tmp_path
    return call


def checkout(run, name, text):
    """A shallow checkout the way actions/checkout makes one, with one staged change."""
    result = run("bash", "-ec", "git init -qb main {0}; cd {0}; git remote add origin file://{1}/origin.git; "
                 "git fetch -q --depth=1 origin +refs/heads/main:refs/remotes/origin/main; git checkout -qB main origin/main; "
                 "echo {2} > f; git add f".format(name, run.root, text))
    assert result.returncode == 0, result.stderr
    return run.root / name


def test_repeat_runs_keep_one_pull_request_and_never_touch_main(run):
    for i in ("one", "two", "three"):
        result = run(str(SCRIPT), "propose", "bot/x", "say " + i, cwd=checkout(run, i, i))
        assert result.returncode == 0, result.stderr
    calls = (run.root / "calls").read_text()
    assert calls.count("pr create") == 1 and calls.count("pr edit 7 --title say") == 2
    show = lambda ref: run("git", "--git-dir=origin.git", "show", ref + ":f").stdout.strip()
    assert (show("main"), show("bot/x")) == ("base", "three")
    assert "workflow run" not in calls


def test_check_starts_both_required_checks_on_the_open_proposal(run):
    assert run(str(SCRIPT), "check", "bot/x").returncode == 0
    assert "workflow run" not in (run.root / "calls").read_text()
    (run.root / "number").write_text("7 aaa bbb\n")
    assert run(str(SCRIPT), "check", "bot/x").returncode == 0
    started = [line for line in (run.root / "calls").read_text().splitlines() if line.startswith("workflow run")]
    inputs = "--ref main -f pr_number=7 -f base_sha=aaa -f head_sha=bbb -f head_ref=bot/x"
    assert started == ["workflow run {} {}".format(name, inputs) for name in (
        "moonshot-gate.yml", "agent-fair-release-attestation.yml")]


def test_nothing_staged_proposes_nothing(run):
    result = run(str(SCRIPT), "propose", "bot/x", "m", cwd=checkout(run, "same", "base"))
    assert result.returncode == 0 and "No changes" in result.stdout
    assert not (run.root / "calls").exists()


def test_waiting_follows_the_open_pull_request(run):
    assert run(str(SCRIPT), "waiting", "bot/x").returncode == 1
    (run.root / "number").write_text("7\n")
    assert run(str(SCRIPT), "waiting", "bot/x").returncode == 0


def test_only_bot_branches(run):
    assert run(str(SCRIPT), "propose", "main", "m").returncode == 2
