#!/usr/bin/env python3
"""
index_cli テスト
================

rebuild の `--include-archived` が単一シャード（`--shard <kind>`）でも効くことを固定する。
"""

import json
from pathlib import Path

import pytest

from interfaces import index_cli, resolver_cli


@pytest.fixture
def plugin_root(tmp_path: Path) -> Path:
    (tmp_path / "_root.md").write_text("# root", encoding="utf-8")
    for slug, canonical in [("Active", "稼働中案件"), ("Gone", "取消案件")]:
        resolver_cli.main(
            [
                "add",
                "--plugin-root",
                str(tmp_path),
                "--kind",
                "projects",
                "--slug",
                slug,
                "--canonical",
                canonical,
                "--target-path",
                f"shards/projects/{slug}/_project.md",
            ]
        )
    resolver_cli.main(
        ["remove", "--plugin-root", str(tmp_path), "--id", "projects/Gone"]
    )
    return tmp_path


def _rebuild(
    plugin_root: Path, capsys: pytest.CaptureFixture[str], *extra: str
) -> dict:  # type: ignore[type-arg]
    capsys.readouterr()  # resolver_cli の出力を捨てる
    exit_code = index_cli.main(["rebuild", "--plugin-root", str(plugin_root), *extra])
    assert exit_code == 0
    return json.loads(capsys.readouterr().out)  # type: ignore[no-any-return]


def _shard_index(plugin_root: Path) -> str:
    return (plugin_root / "shards" / "projects" / "_index.md").read_text(
        encoding="utf-8"
    )


@pytest.mark.cli
class TestRebuildSingleShard:
    def test_default_is_active_only(
        self, plugin_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        result = _rebuild(plugin_root, capsys, "--shard", "projects")
        assert result == {
            "status": "ok",
            "action": "rebuild_shard",
            "shard": "projects",
            "count": 1,
        }
        content = _shard_index(plugin_root)
        assert "稼働中案件" in content
        assert "取消案件" not in content

    def test_include_archived_applies_to_single_shard(
        self, plugin_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        result = _rebuild(
            plugin_root, capsys, "--shard", "projects", "--include-archived"
        )
        assert result["count"] == 2
        content = _shard_index(plugin_root)
        assert "稼働中案件" in content
        assert "取消案件" in content
