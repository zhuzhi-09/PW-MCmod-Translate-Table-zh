# PW-MCmod-Translate-Table-zh

Minecraft 模组的中文名对照表：用玩家习惯的中文叫法，找到对应的 Modrinth 项目。

最初为 [Pixel World](https://github.com/zhuzhi-09/PixelWorld) 启动器的中文搜索整理。

## 收录原则

- 每条都要核对 Modrinth 项目确实存在，并且就是这个模组。
- 只收玩家真的在用的叫法；没有通行中文名的模组不硬翻。
- 不从其他启动器的数据文件复制，也不批量抓取网站。
- 机器翻译的名字不当作正式中文名收录。

## 数据格式

数据在 [`data/mods.json`](data/mods.json)，每个模组一行，按 `slug` 的字母顺序排列：

```json
{"id": "AANobbMI", "slug": "sodium", "title": "Sodium", "name": "钠", "hant": "鈉", "aliases": ["别的叫法"]}
```

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `id` | 是 | Modrinth 项目 ID，不会变。打开 `https://api.modrinth.com/v2/project/<slug>` 看其中的 `id` |
| `slug` | 是 | 项目网址里的名称：`modrinth.com/mod/sodium` 的 `sodium` |
| `title` | 是 | Modrinth 上的英文名 |
| `name` | 是 | 简体中文名，不能和别的模组重复 |
| `hant` | 否 | 中文名的繁体写法，只转换字形，和简体一样时不写 |
| `aliases` | 否 | 玩家也在用的其他叫法，没有就不写 |

名称优先用模组自带的中文译名（jar 里 `assets/<模组>/lang/zh_cn.json` 的创造模式标签页名称），没有时用玩家通行的叫法。

几个模组确实都用同一个叫法时（例如「小地图」），写进 [`data/shared_names.json`](data/shared_names.json)，列出所有用它的 `slug`。

## 补充或纠正

1. 改 `data/mods.json`，新的一行加在哪里都可以。
2. 运行 `python scripts/check.py --fix`。它会整理好顺序和写法，检查格式、重复和叫法冲突，并用 Modrinth 接口核对 `id` 与 `slug`。只需要 Python 3，不用装别的东西。
3. 提一个 PR，写明这个叫法的依据，例如模组自带的中文语言文件或项目页面。

## 生成的数据文件

`python scripts/build.py` 生成给程序用的紧凑文件 `dist/mod-names.json`（不提交到仓库）：

```json
{"format": 1, "updated": 1767225600, "mods": [["AANobbMI", "sodium", "钠", "鈉", []]]}
```

- `format`：格式版本号。结构有不兼容的变化时加 1，程序遇到不认识的版本应该忽略这个文件。
- `updated`：数据最后一次提交的时间（Unix 秒），用来判断哪一份更新。
- `mods`：每项依次是 `id`、`slug`、简体中文名、繁体写法（和简体一样时为 `null`）、别名列表。

## 许可

本仓库的数据和脚本都以 [Apache-2.0](LICENSE) 授权。提交 PR 即表示同意你的内容按同一许可授权。

以后如果加入其他来源的数据，会放在单独的目录里，写明来源和它自己的许可，不与上面的内容混在一起。

本项目与 Mojang、Microsoft、Modrinth 和 MC 百科没有隶属关系。
