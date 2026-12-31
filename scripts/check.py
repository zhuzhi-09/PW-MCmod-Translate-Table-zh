"""检查 data/mods.json。

    python scripts/check.py             检查格式、重复和冲突，并用 Modrinth 接口核对 id 与 slug
    python scripts/check.py --offline   不联网，只检查文件本身
    python scripts/check.py --fix       先把排序和写法整理成标准格式，再检查

只用 Python 标准库。有错误时退出码为 1。
"""

import argparse
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

from modnames import FIELDS, MODS, REQUIRED, SHARED, dump_mods, load

API = "https://api.modrinth.com/v2/projects"
USER_AGENT = "mod-names-check/1.0"
HAN = re.compile(r"[\u3400-\u9fff]")


def normalize(name):
    """比较名字时忽略大小写、空格和标点，与启动器搜索时的规则一致。"""
    return "".join(c for c in name.lower() if unicodedata.category(c)[0] in "LN")


def check_entry(entry):
    """单条的格式。返回问题列表。"""
    if not isinstance(entry, dict):
        return ["不是一个对象"]
    problems = [f"缺少 {k}" for k in REQUIRED if k not in entry]
    problems += [f"不认识的字段 {k}" for k in entry if k not in FIELDS]
    aliases = entry.get("aliases", [])
    if not isinstance(aliases, list) or ("aliases" in entry and not aliases):
        problems.append("aliases 应该是非空的列表，没有别名时不写")
        aliases = []
    texts = [(k, entry[k]) for k in ("id", "slug", "title", "name", "hant") if k in entry]
    texts += [("aliases", a) for a in aliases]
    for key, text in texts:
        if not isinstance(text, str) or not text or text != text.strip():
            problems.append(f"{key} 应该是首尾没有空格的非空文字：{text!r}")
        elif key in ("name", "hant", "aliases") and not HAN.search(text):
            problems.append(f"{key} 里没有中文：{text}")
    if problems:
        return problems
    if not re.fullmatch(r"[0-9A-Za-z]{8}", entry["id"]):
        problems.append(f"id 应该是 8 位字母或数字：{entry['id']}")
    if entry.get("hant") == entry["name"]:
        problems.append("hant 和 name 一样时不用写")
    names = [normalize(n) for n in (entry["name"], *aliases)]
    if len(set(names)) != len(names):
        problems.append("别名之间或别名与中文名重复")
    return problems


def check_conflicts(mods, shared):
    """重复的条目，以及多个模组用同一个叫法。"""
    problems = []
    for key in ("id", "slug"):
        seen = defaultdict(list)
        for m in mods:
            seen[m[key]].append(m["slug"])
        problems += [f"{key} 重复：{v}（{'、'.join(s)}）" for v, s in seen.items() if len(s) > 1]

    names = defaultdict(set)
    users = defaultdict(set)
    label = {}
    for m in mods:
        names[normalize(m["name"])].add(m["slug"])
        for n in (m["name"], *m.get("aliases", [])):
            users[normalize(n)].add(m["slug"])
            label.setdefault(normalize(n), n)
    allowed = {normalize(n): set(slugs) for n, slugs in shared.items()}
    for n, slugs in users.items():
        who = "、".join(sorted(slugs))
        if len(names[n]) > 1:
            problems.append(f"中文名「{label[n]}」重复：{who}。请加上能区分的部分")
        elif len(slugs) > 1 and allowed.get(n) != slugs:
            problems.append(f"「{label[n]}」被多个模组使用：{who}。确实都这么叫时，写进 data/shared_names.json")
    for n in shared:
        if len(users.get(normalize(n), ())) < 2:
            problems.append(f"shared_names.json 里的「{n}」已经没有冲突，请删掉")
    return problems


def fetch(ids):
    url = f"{API}?{urllib.parse.urlencode({'ids': json.dumps(ids)})}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 3:
                raise SystemExit(f"连不上 Modrinth，没有核对 id 与 slug：{e}")
            time.sleep(2**attempt)


def check_modrinth(mods):
    """返回（错误, 提醒）。"""
    projects = {}
    for i in range(0, len(mods), 100):
        projects.update((p["id"], p) for p in fetch([m["id"] for m in mods[i : i + 100]]))
    errors, warnings = [], []
    for m in mods:
        p = projects.get(m["id"])
        if p is None:
            errors.append(f"{m['slug']}：Modrinth 上没有 id 为 {m['id']} 的项目")
        elif p["slug"] != m["slug"]:
            errors.append(f"{m['slug']}：id {m['id']} 对应的是 {p['slug']}（{p['title']}）")
        elif p["project_type"] != "mod":
            errors.append(f"{m['slug']}：不是模组，而是 {p['project_type']}")
        elif p["title"] != m["title"]:
            warnings.append(f"{m['slug']}：Modrinth 上的名称现在是 {p['title']}，表里是 {m['title']}")
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="检查 data/mods.json")
    parser.add_argument("--offline", action="store_true", help="不联网，不核对 Modrinth")
    parser.add_argument("--fix", action="store_true", help="先整理排序和写法")
    args = parser.parse_args()

    mods, shared = load(MODS), load(SHARED)
    errors = []
    for i, m in enumerate(mods, 1):
        where = (isinstance(m, dict) and m.get("slug")) or f"第 {i} 条"
        errors += [f"{where}：{p}" for p in check_entry(m)]
    warnings = []
    if not errors:
        if args.fix:
            MODS.write_text(dump_mods(mods), encoding="utf-8", newline="\n")
        elif MODS.read_text(encoding="utf-8") != dump_mods(mods):
            errors.append("排序或写法不标准，运行 python scripts/check.py --fix 整理")
        errors += check_conflicts(mods, shared)
        if not args.offline:
            more, warnings = check_modrinth(mods)
            errors += more

    for w in warnings:
        print(f"提醒  {w}")
    for e in errors:
        print(f"错误  {e}")
    print(f"共 {len(mods)} 个模组，{len(errors)} 个错误，{len(warnings)} 个提醒")
    return 1 if errors else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
