"""数据模型与临时库：字段口径对齐 description 的统一业务表约定。"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4


@dataclass
class Tag:
    """字典标签：统一业务字段 + 字典中心专有字段。"""

    code: str
    name: str
    org_id: str
    site_id: str = "SITE-001"
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: str = "tester"
    updated_at: datetime | None = None
    deleted_at: datetime | None = None
    status: str = "draft"  # draft / pending / active / deprecated
    aliases: list[str] = field(default_factory=list)
    version: int = 1
    parent_code: str | None = None

    def to_row(self) -> dict[str, Any]:
        return {
            "id": str(self.id),
            "org_id": self.org_id,
            "site_id": self.site_id,
            "code": self.code,
            "name": self.name,
            "status": self.status,
            "aliases": list(self.aliases),
            "version": self.version,
            "parent_code": self.parent_code,
            "created_at": self.created_at.isoformat(),
            "created_by": self.created_by,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }


@dataclass
class AssertionRecord:
    """单环节断言记录：供 flow-assertions.md 逐环节列表。"""

    step: int
    name: str
    function: str
    assertions: list[tuple[str, Any, Any]] = field(default_factory=list)
    elapsed_ms: float = 0.0

    def add(self, label: str, actual: Any, expected: Any) -> None:
        self.assertions.append((label, actual, expected))

    @property
    def count(self) -> int:
        return len(self.assertions)


class TempDB:
    """内存临时库：id 唯一、别名唯一、软删除，等价于 description 的临时数据库。"""

    def __init__(self) -> None:
        self.tags: dict[str, Tag] = {}
        self.refs: list[tuple[str, str]] = []  # (holder_code, target_code)

    def insert(self, tag: Tag) -> None:
        if tag.code in self.tags:
            raise ValueError(f"duplicate code: {tag.code}")
        self.tags[tag.code] = tag

    def get(self, code: str) -> Tag:
        tag = self.tags.get(code)
        if tag is None or tag.deleted_at is not None:
            raise KeyError(code)
        return tag

    def all_aliases(self) -> list[str]:
        out: list[str] = []
        for t in self.tags.values():
            if t.deleted_at is None:
                out.extend(t.aliases)
        return out

    def add_ref(self, holder: str, target: str) -> None:
        self.refs.append((holder, target))

    def refs_to(self, code: str) -> list[str]:
        return [h for h, t in self.refs if t == code]


class FakeReadonlyAPI:
    """小程序只读接口桩：只暴露 active 标签，软删除/停用不可见。"""

    def __init__(self, db: TempDB) -> None:
        self.db = db

    def list(self) -> list[dict[str, Any]]:
        return [
            t.to_row()
            for t in self.db.tags.values()
            if t.status == "active" and t.deleted_at is None
        ]

    def get(self, code: str) -> dict[str, Any] | None:
        for row in self.list():
            if row["code"] == code:
                return row
        return None
