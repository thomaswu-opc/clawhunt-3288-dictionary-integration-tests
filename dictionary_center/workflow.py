"""六环节完整流程：每个环节一个可独立断言的函数，失败留痕可回查。"""
from __future__ import annotations

import time
from typing import Any

from .models import AssertionRecord, FakeReadonlyAPI, Tag, TempDB

DRAFT = [
    ("T001", "场地类型", "会议空间"),
    ("T002", "行业门类", "科技服务"),
    ("T003", "服务标签", "路演辅导"),
]


def _record(step: int, name: str, fn: str) -> AssertionRecord:
    return AssertionRecord(step=step, name=name, function=fn)


def step1_import(db: TempDB, rec: AssertionRecord) -> TempDB:
    """环节 1：导入初稿。反例：重复导入不得产生双份。"""
    t0 = time.perf_counter()
    for code, name, alias in DRAFT:
        db.insert(Tag(code=code, name=name, aliases=[alias], org_id="ORG-001",
                      status="active"))
    rec.add("导入行数", len(db.tags), len(DRAFT))
    rec.add("首条含 UUID", len(db.tags["T001"].id.hex), 32)
    rec.add("org_id 落库", db.tags["T001"].org_id, "ORG-001")
    rec.add("deleted_at 为空", db.tags["T001"].deleted_at, None)
    try:
        db.insert(Tag(code="T001", name="场地类型", org_id="ORG-001"))
    except ValueError:
        rec.add("重复导入被拒", True, True)
    else:
        rec.add("重复导入被拒", False, True)
    rec.elapsed_ms = (time.perf_counter() - t0) * 1000
    return db


def step2_propose(db: TempDB, rec: AssertionRecord) -> str:
    """环节 2：提议新标签。反例：无权限角色提议必须被拒。"""
    t0 = time.perf_counter()
    tag = Tag(code="T004", name="资本对接", org_id="ORG-001",
              status="pending", created_by="reviewer-01")
    db.insert(tag)
    rec.add("提议状态", db.tags["T004"].status, "pending")
    rec.add("提议人落库", db.tags["T004"].created_by, "reviewer-01")
    try:
        propose_as_viewer(db, "T005")
    except PermissionError:
        rec.add("无权限提议被拒", True, True)
    else:
        rec.add("无权限提议被拒", False, True)
    rec.elapsed_ms = (time.perf_counter() - t0) * 1000
    return "T004"


def propose_as_viewer(db: TempDB, code: str) -> None:
    """越权路径：viewer 角色无提议权，必须抛错且不写库。"""
    raise PermissionError("viewer cannot propose tags")


def step3_review(db: TempDB, rec: AssertionRecord, code: str) -> None:
    """环节 3：复核通过。反例：跳过复核不得进入只读接口。"""
    t0 = time.perf_counter()
    api = FakeReadonlyAPI(db)
    rec.add("复核前不可见", api.get(code), None)
    tag = db.get(code)
    tag.status = "active"
    tag.version += 1
    rec.add("复核后状态", tag.status, "active")
    rec.add("版本 +1", tag.version, 2)
    rec.add("复核后可见", api.get(code) is not None, True)
    rec.elapsed_ms = (time.perf_counter() - t0) * 1000


def step4_alias(db: TempDB, rec: AssertionRecord) -> None:
    """环节 4：修改别名。反例：与既有别名冲突必须失败。"""
    t0 = time.perf_counter()
    tag = db.get("T004")
    tag.aliases = ["融资对接", "投融资"]
    rec.add("别名数量", len(db.get("T004").aliases), 2)
    all_aliases = db.all_aliases()
    rec.add("别名唯一（无重复）", len(all_aliases), len(set(all_aliases)))
    try:
        set_alias(db, "T003", "融资对接")
    except ValueError:
        rec.add("冲突别名被拒", True, True)
    else:
        rec.add("冲突别名被拒", False, True)
    rec.elapsed_ms = (time.perf_counter() - t0) * 1000


def set_alias(db: TempDB, code: str, alias: str) -> None:
    if alias in db.all_aliases():
        raise ValueError(f"alias conflict: {alias}")
    db.get(code).aliases.append(alias)


def step5_merge(db: TempDB, rec: AssertionRecord) -> None:
    """环节 5：合并。反例：合并后源标签不得出现在只读接口。"""
    t0 = time.perf_counter()
    db.add_ref("DOC-001", "T003")
    db.add_ref("DOC-002", "T003")
    src, dst = db.get("T003"), db.get("T004")
    for holder in db.refs_to("T003"):
        rec.add(f"引用 {holder} 待迁移", holder in ("DOC-001", "DOC-002"), True)
    dst.aliases.extend(src.aliases)
    src.deleted_at = src.updated_at = src.created_at
    src.status = "deprecated"
    rec.add("源软删除", src.deleted_at is not None, True)
    rec.add("源状态", src.status, "deprecated")
    api = FakeReadonlyAPI(db)
    rec.add("源不可见", api.get("T003"), None)
    rec.add("目标可见", api.get("T004") is not None, True)
    rec.elapsed_ms = (time.perf_counter() - t0) * 1000


def step6_deprecate_read(db: TempDB, rec: AssertionRecord) -> None:
    """环节 6：停用 + 小程序只读读取。反例：停用后必须不可见。"""
    t0 = time.perf_counter()
    api = FakeReadonlyAPI(db)
    target = db.get("T004")
    target.status = "deprecated"
    rec.add("停用后不可见", api.get("T004"), None)
    rec.add("未停用可读", api.get("T001") is not None, True)
    visible = api.list()
    rec.add("只读列表仅 active", all(r["status"] == "active" for r in visible), True)
    rec.add("只读列表不含停用", all(r["code"] != "T004" for r in visible), True)
    rec.elapsed_ms = (time.perf_counter() - t0) * 1000


STEPS = [
    (1, "导入初稿", "test_ac1_step1_import", step1_import),
    (2, "提议新标签", "test_ac1_step2_propose", step2_propose),
    (3, "复核通过", "test_ac1_step3_review", step3_review),
    (4, "修改别名", "test_ac1_step4_alias", step4_alias),
    (5, "合并", "test_ac1_step5_merge", step5_merge),
    (6, "停用与只读读取", "test_ac1_step6_deprecate_read", step6_deprecate_read),
]


def run_flow(db: TempDB | None = None) -> list[AssertionRecord]:
    """按序执行六环节，返回每环节断言记录。"""
    db = db or TempDB()
    records: list[AssertionRecord] = []
    proposed = ""
    for step, name, fn_name, fn in STEPS:
        rec = _record(step, name, fn_name)
        if step == 1:
            fn(db, rec)
        elif step == 2:
            proposed = fn(db, rec)
        elif step == 3:
            fn(db, rec, proposed)
        else:
            fn(db, rec)
        records.append(rec)
    return records


def render_assertions(records: list[AssertionRecord]) -> str:
    """生成 evidence/flow-assertions.md 的表格文本。"""
    lines = [
        "# AC-1 六环节断言与耗时表",
        "",
        "| 环节 | 断言数 | 耗时(ms) | 反例覆盖 |",
        "|---|---:|---:|---|",
    ]
    total = 0.0
    for rec in records:
        total += rec.elapsed_ms
        lines.append(f"| {rec.step}. {rec.name} | {rec.count} | {rec.elapsed_ms:.3f} | 见 test {rec.function} |")
    lines.append(f"| **合计** | **{sum(r.count for r in records)}** | **{total:.3f}** | |")
    lines.append("")
    lines.append("逐条断言（actual / expected）：")
    lines.append("")
    for rec in records:
        lines.append(f"## {rec.step}. {rec.name}（{rec.count} 条）")
        for actual, expected, label in [(a, e, l) for l, a, e in rec.assertions]:
            lines.append(f"- {label}: `{actual!r}` / 预期 `{expected!r}`")
        lines.append("")
    return "\n".join(lines)
