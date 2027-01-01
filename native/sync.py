"""Check out locked sibling projects without modifying local worktrees."""
import argparse
import json
from pathlib import Path
import re
import subprocess

here = Path(__file__).resolve().parent
lock = here / "sources.json"
parser = argparse.ArgumentParser()
parser.add_argument("--update", action="store_true", help="resolve main and update sources.json")
parser.add_argument("--local", type=Path, help="record committed sibling projects instead of GitHub")
args = parser.parse_args()
refs = json.loads(lock.read_text(encoding="utf8"))
def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()

for name in refs:
    if name not in {"codex-channels", "codex-mobile"}:
        raise ValueError(name)
    url = "https://github.com/1720491553-web/" + name + ".git"
    dest = here.parent / "dependencies" / name
    if args.local:
        source = (args.local / name).resolve()
        rev = git("-c", "safe.directory="+source.as_posix(), "-C", source, "rev-parse", "HEAD")
    elif args.update:
        rev = git("ls-remote", "--exit-code", url, "refs/heads/main").split()[0]
    else:
        rev = refs[name]
    if not re.fullmatch("[0-9a-f]{40}", rev):
        raise ValueError("需要完整的 Git 提交 ID")
    if not args.local:
        if dest.exists():
            if git("-C", dest, "status", "--porcelain") or git("-C", dest, "remote", "get-url", "origin") != url:
                raise SystemExit(f"请检查本地依赖目录 {dest}，已停止同步")
        else:
            dest.mkdir(parents=True)
            git("init", dest)
            git("-C", dest, "remote", "add", "origin", url)
        git("-C", dest, "fetch", "--depth=1", "origin", rev)
        git("-C", dest, "checkout", "--detach", rev)
        if not (dest / "native/pyproject.toml").is_file():
            raise SystemExit("上游尚未发布原生版本")
    refs[name] = rev
    print(name, rev)
if args.local or args.update:
    lock.write_text(json.dumps(refs, indent=2)+"\n", encoding="utf8")
