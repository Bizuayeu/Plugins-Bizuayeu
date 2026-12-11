#!/usr/bin/env python3
"""
quality_cli テスト
==================

verify-wikilinks が走査する Markdown の範囲を固定する。

- 案件の本文 `_project.md`（shards / archive）と知見カテゴリの `_index.md` は検査する
- 生成物（`shards/<kind>/_index.md`・ルートの `_index.md`・`_root.md`・
  `_alias_resolver.md`）は読み飛ばす
"""

import json
from pathlib import Path

import pytest

from interfaces import quality_cli

_GHOST_LINK = "[[projects/Ghost]]"


@pytest.fixture
def plugin_root(tmp_path: Path) -> Path:
    (tmp_path / "_root.md").write_text(f"# root\n{_GHOST_LINK}\n", encoding="utf-8")
    return tmp_path


def _write(plugin_root: Path, rel_path: str) -> None:
    path = plugin_root / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# page\n\n{_GHOST_LINK}\n", encoding="utf-8")


def _broken_files(plugin_root: Path, capsys: pytest.CaptureFixture[str]) -> set[str]:
    exit_code = quality_cli.main(
        ["verify-wikilinks", "--plugin-root", str(plugin_root)]
    )
    assert exit_code == 0
    result = json.loads(capsys.readouterr().out)
    assert result["status"] == "ok"
    return {item["file"] for item in result["broken"]}


@pytest.mark.cli
class TestVerifyWikilinksScanScope:
    def test_project_page_in_shards_is_scanned(
        self, plugin_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        _write(plugin_root, "shards/projects/MaruMaru/_project.md")
        assert _broken_files(plugin_root, capsys) == {
            "shards/projects/MaruMaru/_project.md"
        }

    def test_project_page_in_archive_is_scanned(
        self, plugin_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        _write(plugin_root, "archive/projects/BatsuBatsu/_project.md")
        assert _broken_files(plugin_root, capsys) == {
            "archive/projects/BatsuBatsu/_project.md"
        }

    def test_knowledge_category_index_is_scanned(
        self, plugin_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """知見カテゴリの `_index.md` は resolver の target_path（生成物ではない）"""
        _write(plugin_root, "shards/knowledge/Hoki/_index.md")
        assert _broken_files(plugin_root, capsys) == {"shards/knowledge/Hoki/_index.md"}

    def test_generated_files_are_skipped(
        self, plugin_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        for rel_path in [
            "_index.md",
            "shards/_root.md",
            "shards/_alias_resolver.md",
            "shards/projects/_index.md",
            "shards/clients/_index.md",
            "shards/vendors/_index.md",
            "shards/knowledge/_index.md",
        ]:
            _write(plugin_root, rel_path)
        assert _broken_files(plugin_root, capsys) == set()

    def test_regular_article_is_scanned(
        self, plugin_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        _write(plugin_root, "shards/vendors/Acme.md")
        assert _broken_files(plugin_root, capsys) == {"shards/vendors/Acme.md"}
