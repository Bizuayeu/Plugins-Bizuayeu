---
name: wiki-client-remove
description: 得意先を論理削除（archive_status を removed にする）。取引終了時に使用。
---

# /wiki-client-remove

得意先を `archive_status: removed` で論理削除します。

## 動作

[client-manager.md](../skills/wiki/client-manager.md) スキルに委譲。

```bash
python -m interfaces.resolver_cli remove \
  --plugin-root <plugin_root> \
  --id clients/<Slug>
```

## 関連

- [client-manager.md](../skills/wiki/client-manager.md)
