"""生成启动器用的紧凑数据文件 dist/mod-names.json。

    python scripts/build.py

格式见 README 的「生成的数据文件」。改了结构、旧程序读不了时，把 FORMAT 加 1。
"""

import json
import subprocess
import sys

from modnames import MODS, ROOT, load

FORMAT = 1
OUT = ROOT / "dist" / "mod-names.json"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def updated():
    """数据最后一次提交的时间（Unix 秒）。同一个提交生成的文件总是一样的。"""
    if git("status", "--porcelain", "--", "data"):
        print("注意：data/ 有没提交的改动，updated 仍是上一次提交的时间", file=sys.stderr)
    return int(git("log", "-1", "--format=%ct", "--", "data") or 0)


def main():
    rows = [
        [m["id"], m["slug"], m["name"], m.get("hant"), m.get("aliases", [])]
        for m in sorted(load(MODS), key=lambda m: m["slug"])
    ]
    data = {"format": FORMAT, "updated": updated(), "mods": rows}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT).as_posix()}：{len(rows)} 个模组，{len(text.encode())} 字节")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    main()
