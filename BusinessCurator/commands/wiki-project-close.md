---
name: wiki-project-close
description: 案件を取消として論理削除する（archive_status を removed にする）。完工は /wiki-archive で行い、close した案件は /wiki-archive できない。
---

# /wiki-project-close

案件を resolver 上で論理削除（`archive_status: removed`）します。取消・登録の誤りなど、完工せずに外す案件に使います。実ファイルは動きません。

## 動作

[project-manager.md](../skills/wiki/project-manager.md) スキルに委譲。

```bash
python -m interfaces.resolver_cli remove \
  --plugin-root <plugin_root> \
  --id projects/<Slug>
```

## 使用例

```text
/wiki-project-close MaruMaru
```

## 注意

- 案件の完工は `/wiki-archive` だけで行います（完工確認・知見抽出・`archive/projects/` への移動）。このコマンドは完工の前段ではありません
- close した案件は `/wiki-archive` できません（`removed` のレコードは完工アーカイブ不可）
- 今の CLI には close を戻すコマンドがありません。戻すときは `_alias_resolver.md` を手で直します

## 関連

- [project-manager.md](../skills/wiki/project-manager.md)
- `/wiki-archive`: 完工案件のアーカイブ（ファイル移動 + 知見抽出）
