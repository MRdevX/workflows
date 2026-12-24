#!/usr/bin/env python3
"""Run version.yml's bump script against merges with no feat or fix.

The reusable workflow checks out the caller, so this test extracts the bump
step from version.yml and runs it in a temporary repository whose origin is a
local bare remote. A merge with no conventional feat or fix must still produce
the next patch tag.
"""

from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile


ROOT = pathlib.Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/version.yml"
FIXTURE_COG = pathlib.Path(__file__).resolve().parent / "cog.toml"


def extract_bump_script(workflow: pathlib.Path) -> str:
    lines = workflow.read_text(encoding="utf-8").splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip() == "- name: Bump and push":
            start = index
            break
    if start is None:
        raise SystemExit("version.yml has no Bump and push step")

    run_at = None
    for index in range(start, len(lines)):
        if lines[index].strip() == "run: |":
            run_at = index
            break
        if index > start and lines[index].startswith("      - "):
            break
    if run_at is None:
        raise SystemExit("Bump and push step has no run script")

    body: list[str] = []
    for line in lines[run_at + 1 :]:
        if line.startswith("          "):
            body.append(line[10:])
            continue
        if line.strip() == "":
            body.append("")
            continue
        break
    script = "\n".join(body).rstrip() + "\n"
    if "cog bump --auto" not in script:
        raise SystemExit("extracted bump script does not call cog bump --auto")
    return script


def run(args: list[str], cwd: pathlib.Path, env: dict[str, str] | None = None) -> None:
    subprocess.run(args, cwd=cwd, env=env, check=True)


def git(repo: pathlib.Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def write(repo: pathlib.Path, name: str, contents: str) -> None:
    (repo / name).write_text(contents, encoding="utf-8")


def commit(repo: pathlib.Path, message: str) -> None:
    run(["git", "add", "-A"], repo)
    run(["git", "commit", "-m", message], repo)


def prepare_repo(root: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    origin = root / "origin.git"
    repo = root / "repo"
    run(["git", "init", "--bare", "-b", "main", str(origin)], root)
    run(["git", "init", "-b", "main", str(repo)], root)
    run(["git", "config", "user.name", "fixture"], repo)
    run(["git", "config", "user.email", "fixture@example.invalid"], repo)
    run(["git", "config", "commit.gpgsign", "false"], repo)
    run(["git", "config", "tag.gpgsign", "false"], repo)
    run(["git", "remote", "add", "origin", str(origin)], repo)
    write(repo, "cog.toml", FIXTURE_COG.read_text(encoding="utf-8"))
    write(repo, "README.md", "fixture\n")
    commit(repo, "feat: initial")
    write(repo, "VERSION", "0.1.0\n")
    commit(repo, "chore(version): v0.1.0 [skip ci]")
    run(["git", "tag", "v0.1.0"], repo)
    run(["git", "push", "-u", "origin", "main", "v0.1.0"], repo)
    return repo, origin


def merge_commit(repo: pathlib.Path, branch: str, path: str, contents: str, message: str) -> None:
    run(["git", "checkout", "-b", branch], repo)
    write(repo, path, contents)
    commit(repo, message)
    run(["git", "checkout", "main"], repo)
    run(["git", "merge", "--no-ff", branch, "-m", f"Merge pull request from {branch}"], repo)


def bump(repo: pathlib.Path, script: str) -> dict[str, str]:
    output = repo.parent / "github_output"
    summary = repo.parent / "github_summary"
    output.write_text("", encoding="utf-8")
    summary.write_text("", encoding="utf-8")
    env = os.environ.copy()
    env.update(
        {
            "BRANCH": "main",
            "GITHUB_OUTPUT": str(output),
            "GITHUB_STEP_SUMMARY": str(summary),
        }
    )
    result = subprocess.run(
        ["bash", "-c", script],
        cwd=repo,
        env=env,
        text=True,
        capture_output=True,
    )
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode != 0:
        raise SystemExit(f"bump script exited {result.returncode}")
    parsed: dict[str, str] = {}
    for line in output.read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("=")
        parsed[key] = value
    return parsed


def expect_tag(repo: pathlib.Path, origin: pathlib.Path, outputs: dict[str, str], tag: str) -> None:
    version = tag.removeprefix("v")
    head = git(repo, "rev-parse", "HEAD")
    if outputs.get("tag") != tag or outputs.get("version") != version or outputs.get("sha") != head:
        raise SystemExit(f"unexpected outputs {outputs!r}, want tag {tag} at {head}")
    if git(repo, "describe", "--tags", "--exact-match", "HEAD") != tag:
        raise SystemExit(f"HEAD is not tagged {tag}")
    remote_head = git(origin, "rev-parse", "refs/heads/main")
    remote_tag = git(origin, "rev-parse", f"refs/tags/{tag}")
    if remote_head != head or remote_tag != head:
        raise SystemExit(f"origin is missing {tag} at {head}")
    subject = git(repo, "log", "-1", "--format=%s")
    if subject != f"chore(version): {tag} [skip ci]":
        raise SystemExit(f"unexpected version commit subject {subject!r}")


def case(name: str, build, expected: str, script: str) -> None:
    print(f"== {name} ==")
    with tempfile.TemporaryDirectory() as tmp:
        repo, origin = prepare_repo(pathlib.Path(tmp))
        build(repo)
        run(["git", "push", "origin", "main"], repo)
        outputs = bump(repo, script)
        expect_tag(repo, origin, outputs, expected)
        print(f"ok {expected}")


def main() -> None:
    script = extract_bump_script(WORKFLOW)

    def no_conventional(repo: pathlib.Path) -> None:
        merge_commit(repo, "docs-merge", "README.md", "fixture\nmerge without feat or fix\n", "Update workspace floors (#1)")

    def chore_only(repo: pathlib.Path) -> None:
        merge_commit(repo, "chore-merge", "README.md", "fixture\nchore merge\n", "chore: housekeeping")

    def feature(repo: pathlib.Path) -> None:
        merge_commit(repo, "feat-merge", "README.md", "fixture\nfeature merge\n", "feat: add a fixture note")

    case("merge with no conventional feat or fix", no_conventional, "v0.1.1", script)
    case("merge with only chore commits", chore_only, "v0.1.1", script)
    case("merge with a feat still bumps minor", feature, "v0.2.0", script)


if __name__ == "__main__":
    main()
