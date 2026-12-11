---
description: Gmail アカウントの全ラベル一覧を取得する
---

# /gmail-labels

Gmail アカウントに存在する全ラベル (system + user) を JSON で出力します。
バックアップ時のラベル指定前に、正しいラベル名を確認する用途で使用します。

## 使い方

```bash
python -m interfaces.labels_cli \
  --email <address> \
  --client-secret <path> \
  [--config-dir <path>] [--account-label <short-name>]
```

- `--config-dir`: token の置き場（デフォルト: Platform 固有）
- `--account-label`: token ファイル名用の短縮ラベル。`/gmail-auth` の `--label` と同じ値を渡す（デフォルト: email のローカル部）

## 実行例

```bash
cd /path/to/GmailGrabber
PYTHONPATH=scripts python -m interfaces.labels_cli \
  --email togami-log@meguru-construction.example.jp \
  --client-secret ~/.gmailgrabber/client_secret.json
```

## 出力

```json
{
  "status": "ok",
  "email": "togami-log@meguru-construction.example.jp",
  "label_count": 24,
  "labels": [
    {"id": "INBOX", "name": "INBOX", "type": "system"},
    {"id": "Label_123", "name": "案件/高尾", "type": "user"}
  ]
}
```
