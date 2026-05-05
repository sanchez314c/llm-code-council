import subprocess
import tempfile
from pathlib import Path

import pytest

from council.apply import apply_diff, apply_diffs, git_commit, git_head, git_reset_hard
from council.consensus import dedupe_overlapping, tally
from council.schemas import Critique, Diff, Vote


@pytest.fixture
def tmp_repo():
    with tempfile.TemporaryDirectory() as d:
        repo = Path(d)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@t"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "T"], check=True)
        f = repo / "hello.py"
        f.write_text("def hello():\n    return 'world'\n")
        subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "init"], check=True)
        yield repo


def test_apply_diff_match(tmp_repo):
    d = Diff(file="hello.py", search="'world'", replace="'universe'")
    assert apply_diff(tmp_repo, d) is True
    assert "'universe'" in (tmp_repo / "hello.py").read_text()


def test_apply_diff_no_match(tmp_repo):
    d = Diff(file="hello.py", search="NOT_PRESENT", replace="X")
    assert apply_diff(tmp_repo, d) is False


def test_apply_diff_missing_file(tmp_repo):
    d = Diff(file="nope.py", search="x", replace="y")
    assert apply_diff(tmp_repo, d) is False


def test_apply_diff_path_traversal(tmp_repo):
    d = Diff(file="../../../etc/passwd", search="root", replace="hacked")
    assert apply_diff(tmp_repo, d) is False


def test_apply_diff_empty_search(tmp_repo):
    d = Diff(file="hello.py", search="", replace="injected")
    assert apply_diff(tmp_repo, d) is False


def test_apply_diffs_mixed(tmp_repo):
    good = Diff(file="hello.py", search="'world'", replace="'cosmos'")
    bad = Diff(file="hello.py", search="NOPE", replace="X")
    applied, rejected = apply_diffs(tmp_repo, [good, bad])
    assert len(applied) == 1
    assert len(rejected) == 1


def test_git_commit_and_revert(tmp_repo):
    pre = git_head(tmp_repo)
    assert apply_diff(tmp_repo, Diff(file="hello.py", search="'world'", replace="'mars'"))
    sha = git_commit(tmp_repo, "test")
    assert sha and sha != pre
    assert "'mars'" in (tmp_repo / "hello.py").read_text()
    git_reset_hard(tmp_repo, pre)
    assert "'world'" in (tmp_repo / "hello.py").read_text()
    assert git_head(tmp_repo) == pre


def _mk_crit(agent, file, issue, search, replace, sev="bug"):
    return Critique(
        agent=agent, file=file, line_start=1, line_end=1,
        issue=issue, severity=sev,
        proposed_diff=Diff(file=file, search=search, replace=replace),
    )


def test_tally_approves_on_k():
    c = _mk_crit("skeptic", "a.py", "null deref", "x", "y")
    votes = [
        Vote(agent="architect", critique_id=c.id, stance="agree"),
        Vote(agent="tester", critique_id=c.id, stance="agree"),
    ]
    approved, contested = tally([c], votes, k_approve=3)
    assert [x.id for x in approved] == [c.id]
    assert contested == []


def test_tally_below_threshold():
    c = _mk_crit("skeptic", "a.py", "null deref", "x", "y")
    votes = [Vote(agent="architect", critique_id=c.id, stance="agree")]
    approved, contested = tally([c], votes, k_approve=3)
    assert approved == []
    assert contested == []


def test_tally_contested_on_counter():
    c = _mk_crit("skeptic", "a.py", "null deref", "x", "y")
    counter = Diff(file="a.py", search="x", replace="z")
    votes = [Vote(agent="architect", critique_id=c.id, stance="counter", counter_diff=counter)]
    approved, contested = tally([c], votes, k_approve=3)
    assert approved == []
    assert len(contested) == 1


def test_dedupe_overlapping():
    c1 = _mk_crit("a", "f.py", "i1", "foo bar baz", "X")
    c2 = _mk_crit("b", "f.py", "i2", "foo bar", "Y")   # substring of c1.search, clashes
    c3 = _mk_crit("c", "f.py", "i3", "qux", "Z")       # non-overlap, kept
    kept = dedupe_overlapping([c1, c2, c3])
    assert {k.id for k in kept} == {c1.id, c3.id}
