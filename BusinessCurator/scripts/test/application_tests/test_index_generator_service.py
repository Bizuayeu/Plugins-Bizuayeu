#!/usr/bin/env python3
"""
application/indexing/index_generator_service.py テスト
======================================================

単一シャードの再生成が include_archived を受けることを固定する。
"""

import pytest

from application.indexing.index_generator_service import IndexGeneratorService
from application.resolver.resolver_service import ResolverService
from domain.indexing.index_entry import IndexEntry
from domain.types.shard import ShardKind
from test.test_helpers import FakeAliasResolverRepository, build_alias_record


class _SpyFormatter:
    def __init__(self) -> None:
        self.shard_calls: list[tuple[ShardKind, list[IndexEntry]]] = []

    def format_root(self, grouped: dict[str, list[IndexEntry]]) -> str:
        return "root"

    def format_shard(self, kind: ShardKind, entries: list[IndexEntry]) -> str:
        self.shard_calls.append((kind, list(entries)))
        return f"shard:{kind}"


class _SpyFileRepo:
    def __init__(self) -> None:
        self.shards: dict[str, str] = {}

    def save_root_index(self, content: str) -> None:
        pass

    def save_shard_index(self, kind: ShardKind, content: str) -> None:
        self.shards[kind] = content


def _make_service() -> tuple[IndexGeneratorService, _SpyFormatter]:
    repo = FakeAliasResolverRepository(
        initial=[
            build_alias_record(slug="Active", canonical="稼働中"),
            build_alias_record(
                slug="Done", canonical="完工", archive_status="completed"
            ),
            build_alias_record(slug="Gone", canonical="取消", archive_status="removed"),
            build_alias_record(kind="vendors", slug="Acme", canonical="別シャード"),
        ]
    )
    formatter = _SpyFormatter()
    service = IndexGeneratorService(ResolverService(repo), _SpyFileRepo(), formatter)
    return service, formatter


class TestRegenerateShard:
    @pytest.mark.unit
    def test_default_is_active_only(self) -> None:
        service, formatter = _make_service()
        count = service.regenerate_shard("projects")
        assert count == 1
        _, entries = formatter.shard_calls[-1]
        assert [e.canonical for e in entries] == ["稼働中"]

    @pytest.mark.unit
    def test_include_archived_adds_completed_and_removed(self) -> None:
        service, formatter = _make_service()
        count = service.regenerate_shard("projects", include_archived=True)
        assert count == 3
        kind, entries = formatter.shard_calls[-1]
        assert kind == "projects"
        assert sorted(e.canonical for e in entries) == ["取消", "完工", "稼働中"]
