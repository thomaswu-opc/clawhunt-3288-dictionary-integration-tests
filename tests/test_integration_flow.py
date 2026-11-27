"""AC-1：六环节完整流程集成测试（导入/提议/复核/合并/停用/只读读取）。

每个环节一个 test_ac1_stepN_* 用例，全部走同一虚构字典与临时库。
"""
from __future__ import annotations

import unittest

from dictionary_center.models import TempDB
from dictionary_center.workflow import STEPS, run_flow


class TestAc1FullFlow(unittest.TestCase):
    def setUp(self) -> None:
        self.db = TempDB()
        self.records = run_flow(self.db)

    def test_ac1_all_six_steps_pass(self) -> None:
        self.assertEqual(len(self.records), 6)
        for rec in self.records:
            with self.subTest(step=rec.step, name=rec.name):
                self.assertGreater(rec.count, 0)
                for label, actual, expected in rec.assertions:
                    self.assertEqual(actual, expected, f"{rec.name} / {label}")

    def test_ac1_step1_import_creates_draft_rows(self) -> None:
        # 完整流程后共 4 条（3 条导入 + 1 条提议）；中间态由 step1 断言记录覆盖
        self.assertEqual(len(self.db.tags), 4)
        self.assertEqual(self.db.tags["T001"].org_id, "ORG-001")
        self.assertIsNone(self.db.tags["T001"].deleted_at)
        self.assertEqual(self.db.tags["T001"].status, "active")

    def test_ac1_step2_propose_then_reviewed(self) -> None:
        # T004 提议时为 pending → step3 复核 active → step6 停用 deprecated
        self.assertEqual(self.db.tags["T004"].status, "deprecated")
        self.assertEqual(self.db.tags["T004"].created_by, "reviewer-01")

    def test_ac1_step3_review_bumps_version(self) -> None:
        self.assertEqual(self.db.tags["T004"].version, 2)  # 复核后不再变动
        self.assertEqual(self.db.tags["T004"].status, "deprecated")  # 最终停用态

    def test_ac1_step4_alias_conflict_rejected(self) -> None:
        aliases = self.db.all_aliases()
        self.assertEqual(len(aliases), len(set(aliases)))
        self.assertIn("融资对接", self.db.tags["T004"].aliases)

    def test_ac1_step5_merge_soft_deletes_source(self) -> None:
        self.assertIsNotNone(self.db.tags["T003"].deleted_at)
        self.assertEqual(self.db.tags["T003"].status, "deprecated")

    def test_ac1_step6_readonly_hides_deprecated(self) -> None:
        from dictionary_center.models import FakeReadonlyAPI

        api = FakeReadonlyAPI(self.db)
        self.assertIsNone(api.get("T003"))
        self.assertIsNone(api.get("T004"))
        self.assertIsNotNone(api.get("T001"))

    def test_ac1_flow_records_cover_every_step(self) -> None:
        names = {r.function for r in self.records}
        for _, _, fn_name, _ in STEPS:
            self.assertIn(fn_name, names)


if __name__ == "__main__":
    unittest.main()
