"""数据文件的读写，供 check.py 和 build.py 共用。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODS = ROOT / "data" / "mods.json"
SHARED = ROOT / "data" / "shared_names.json"

# 每条的字段，按这个顺序写
FIELDS = ("id", "slug", "title", "name", "hant", "aliases")
REQUIRED = ("id", "slug", "title", "name")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump_mods(mods):
    """标准写法：每个模组一行，按 slug 排序，字段顺序固定。"""
    rows = [
        "  " + json.dumps({k: m[k] for k in FIELDS if k in m}, ensure_ascii=False)
        for m in sorted(mods, key=lambda m: m["slug"])
    ]
    return "[\n" + ",\n".join(rows) + "\n]\n"
