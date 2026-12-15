import os, shutil, subprocess, sys, tempfile
from pathlib import Path

INNER = Path(r"d:\yzc3582\files_new\Projects\MineSweeperTetris-Analysis-Outer\MineSweeperTetris-Analysis")
SCRIPT = INNER / "AI" / "sync_upstream.py"
TMP = Path(tempfile.mkdtemp(prefix="mst_sync_test_"))
print("TMP:", TMP)


def run(cmd, cwd=None, env=None, check=True):
    p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, env=env)
    if check and p.returncode != 0:
        raise RuntimeError(f"cmd failed {cmd}: {p.stdout.decode('utf-8','replace')}\n{p.stderr.decode('utf-8','replace')}")
    return p


def git(cwd, *args, check=True):
    return run(["git", *args], cwd=cwd, check=check)


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, bytes):
        path.write_bytes(data)
    else:
        path.write_text(data, encoding="utf-8", newline="\n")


def commit(repo, msg):
    git(repo, "add", "-A")
    git(repo, "commit", "-m", msg)
    return git(repo, "rev-parse", "HEAD").stdout.decode().strip()


up = TMP / "upstream"
up.mkdir()
git(up, "init", "-b", "main")
git(up, "config", "user.name", "Upstream Author")
git(up, "config", "user.email", "up@example.com")
write(up / "src/main.cpp", "// main base\n")
write(up / "release32/app.exe", b"\x00BIN-BASE\xff")
write(up / "storeimage/a.png", b"imgA")
write(up / "video/0/ffmpeg_make.bat", "@echo off\nrem video base\n")
write(up / "bugtest2/log.txt", "log base\n")
write(up / "conflict.txt", "upstream-base\n")
base = commit(up, "base commit")
write(up / "src/main.cpp", "// main v2\n")
write(up / "release32/app.exe", b"\x00BIN-U1\xff")
write(up / "docs/new file.txt", "doc v1\n")
write(up / "storeimage/new.png", b"imgNEW")
write(up / "test/generated.exe", b"testbin")
write(up / "bugtest7/new.txt", "bugtest7 log\n")
u1 = commit(up, "feat: update main, binary and docs\n\nDetails line")
git(up, "mv", "src/main.cpp", "src/core.cpp")
git(up, "rm", "storeimage/a.png")
git(up, "mv", "docs/new file.txt", "docs/renamed file.txt")
write(up / "release32/app.exe", b"\x00BIN-U2\xff")
u2 = commit(up, "refactor: rename files")
write(up / "bugtest2/log.txt", "log upstream update\n")
write(up / "sdk/foo.h", "// valve sdk\n")
write(up / "src/extra.cpp", "// extra\n")
git(up, "rm", "docs/renamed file.txt")
u3 = commit(up, "fix: bugtest log and extra")
write(up / "conflict.txt", "upstream-changed\n")
u4 = commit(up, "change conflict")
git(up, "branch", "upto-u2", u2)
print("UPSTREAM:", {k: v[:8] for k, v in [("base", base), ("u1", u1), ("u2", u2), ("u3", u3), ("u4", u4)]})

target = TMP / "target"
target.mkdir()
git(target, "init", "-b", "main")
git(target, "config", "user.name", "Cleanup Bot")
git(target, "config", "user.email", "bot@example.com")
write(target / ".gitignore", (INNER / ".gitignore").read_text(encoding="utf-8"))
write(target / ".trash/README.md", (INNER / ".trash/README.md").read_text(encoding="utf-8"))
write(target / "src/main.cpp", "// main base\n")
write(target / "release32/app.exe", b"\x00BIN-BASE\xff")
write(target / ".trash/video/0/ffmpeg_make.bat", "@echo off\nrem video base\n")
write(target / ".trash/bugtest2/log.txt", "log base\n")
write(target / "conflict.txt", "local-different\n")
write(target / "AI/sync_state.json", '{\n  "schema": 1,\n  "last_synced_upstream": "' + base + '",\n  "history": []\n}\n')
tbase = commit(target, "target base")
warn_target = TMP / "target_warn"
shutil.copytree(target, warn_target)
gi = warn_target / ".gitignore"
gi.write_text(gi.read_text(encoding="utf-8").replace("/sdk/\n", ""), encoding="utf-8", newline="\n")
commit(warn_target, "remove sdk rule for warning test")

env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"


def sync(*extra, check=True):
    cmd = [sys.executable, str(SCRIPT), "--target-dir", str(target),
           "--upstream", str(up), *extra]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    out = p.stdout.decode("utf-8", "replace")
    err = p.stderr.decode("utf-8", "replace")
    if check and p.returncode != 0:
        raise RuntimeError(f"sync failed {cmd}\nexit={p.returncode}\n{out}\n{err}")
    return p.returncode, out, err


def head(repo):
    return git(repo, "rev-parse", "HEAD").stdout.decode().strip()


def status_clean(repo):
    return git(repo, "status", "--porcelain").stdout.decode().strip() == ""
# 1. dry-run
h0 = head(target)
rc, out, err = sync("--dry-run")
assert rc == 0 and "dry-run 汇总：4 个提交" in out, out
assert "半清理映射 bugtest7/new.txt -> .trash/bugtest7/new.txt" in out, out
assert "丢弃[full] storeimage/new.png" in out, out
assert head(target) == h0 and status_clean(target)
print("[PASS] dry-run")

# 2. sync U1..U2
rc, out, err = sync("--until-commit", u2)
assert rc == 0 and "同步完成：应用 2 个上游提交" in out, out + err
assert status_clean(target)
assert head(target) != h0
assert (target / "src/core.cpp").read_text(encoding="utf-8") == "// main v2\n"
assert not (target / "src/main.cpp").exists()
assert (target / "release32/app.exe").read_bytes() == b"\x00BIN-U2\xff"
assert (target / ".trash/bugtest7/new.txt").read_text(encoding="utf-8") == "bugtest7 log\n"
assert "## 上游同步记录" in (target / ".trash/README.md").read_text(encoding="utf-8")
tracked = git(target, "ls-files").stdout.decode("utf-8", "replace").splitlines()
assert not any(p.startswith(("storeimage/", "test/", "sdk/")) for p in tracked), tracked
import json
state = json.loads((target / "AI/sync_state.json").read_text(encoding="utf-8"))
assert state["last_synced_upstream"] == u2
log = git(target, "log", "-2", "--format=%B").stdout.decode("utf-8", "replace")
assert u1 in log and u2 in log and "Upstream-Commit:" in log
print("[PASS] sync U1-U2 (normal binary rename, full drop, half map, state/readme)")

# 3. idempotence via branch upto-u2
h2 = head(target)
rc, out, err = sync("--upstream-branch", "upto-u2")
assert rc == 0 and "已是最新" in out, out + err
assert head(target) == h2 and status_clean(target)
print("[PASS] idempotent latest check")

# 4. U3 conflict without allow
rc, out, err = sync(check=False)
assert rc == 2 and "拒绝静默覆盖" in err, out + err
assert head(target) == h2 and status_clean(target)
assert not (target / "src/extra.cpp").exists()
assert json.loads((target / "AI/sync_state.json").read_text(encoding="utf-8"))["last_synced_upstream"] == u2
print("[PASS] half-clean overwrite conflict + rollback")

# 5. U3 with allow overwrite
rc, out, err = sync("--allow-trash-overwrite", "--until-commit", u3)
assert rc == 0 and "同步完成：应用 1 个上游提交" in out, out + err
assert status_clean(target)
assert (target / ".trash/bugtest2/log.txt").read_text(encoding="utf-8") == "log upstream update\n"
assert (target / "src/extra.cpp").read_text(encoding="utf-8") == "// extra\n"
assert not (target / "docs/renamed file.txt").exists()
assert not (target / "sdk/foo.h").exists()
tracked = git(target, "ls-files").stdout.decode("utf-8", "replace").splitlines()
assert not any(p.startswith(("storeimage/", "test/", "sdk/")) for p in tracked), tracked
assert json.loads((target / "AI/sync_state.json").read_text(encoding="utf-8"))["last_synced_upstream"] == u3
h3 = head(target)
print("[PASS] allow trash overwrite + normal delete/add + drop")

# 6. U4 normal conflict
rc, out, err = sync(check=False)
assert rc == 2 and "修改冲突" in err, out + err
assert head(target) == h3 and status_clean(target)
assert (target / "conflict.txt").read_text(encoding="utf-8") == "local-different\n"
assert json.loads((target / "AI/sync_state.json").read_text(encoding="utf-8"))["last_synced_upstream"] == u3
print("[PASS] normal conflict + rollback")

# 7. gitignore mismatch warning + HTTPS rejection
cmd = [sys.executable, str(SCRIPT), "--target-dir", str(warn_target),
       "--upstream", str(up), "--dry-run", "--until-commit", u1]
p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
err = p.stderr.decode("utf-8", "replace")
assert p.returncode == 0 and "内置【全清理】规则未出现在 .gitignore" in err and "/sdk/" in err, err
cmd = [sys.executable, str(SCRIPT), "--target-dir", str(warn_target),
       "--upstream", "https://github.com/axpokl/MineSweeperTetris.git", "--dry-run"]
p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
err = p.stderr.decode("utf-8", "replace")
assert p.returncode == 2 and "禁止使用 HTTP(S)" in err, err
print("[PASS] gitignore mismatch warning + HTTPS rejection")

# 8. --no-half-clean-map preview
rc, out, err = sync("--last-synced", base, "--until-commit", u1, "--no-half-clean-map", "--dry-run")
assert rc == 0 and "丢弃[half-disabled] bugtest7/new.txt" in out, out
print("[PASS] --no-half-clean-map preview")

print("ALL TESTS PASSED")
print("KEEP_TMP=" + str(TMP))

