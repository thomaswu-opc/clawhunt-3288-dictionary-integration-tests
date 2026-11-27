"""AC-2：三个页面组件测试（标签树 / 编辑抽屉 / 复核队列）。

Python 侧验证逻辑契约（与 frontend/*.test.tsx 共享同一份约定）。
"""
from __future__ import annotations

import unittest

from dictionary_center.components import (
    DrawerProps, EditDrawer, ReviewItem, ReviewQueue, TagTree, TreeNode,
)


class TestAc2TagTree(unittest.TestCase):
    def _tree(self, **kw: object) -> TagTree:
        nodes = [
            TreeNode("T001", "场地类型", [TreeNode("T001-01", "会议空间")]),
            TreeNode("T002", "行业门类"),
        ]
        return TagTree(nodes, **kw)

    def test_ac2_tag_tree_renders_hierarchy(self) -> None:
        tree = self._tree()
        self.assertEqual(tree.render(), ["T001", "T002"])
        self.assertEqual(len(tree._find(tree.nodes, "T001").children), 1)

    def test_ac2_tag_tree_expand_collapse(self) -> None:
        tree = self._tree()
        tree.toggle("T001")
        self.assertIn("T001", tree.expanded)
        tree.toggle("T001")
        self.assertNotIn("T001", tree.expanded)

    def test_ac2_tag_tree_select_callback(self) -> None:
        seen: list[str] = []
        tree = self._tree(on_select=seen.append)
        tree.select("T002")
        self.assertEqual(tree.selected, "T002")
        self.assertEqual(seen, ["T002"])

    def test_ac2_tag_tree_lazy_load_once(self) -> None:
        tree = self._tree()
        node = tree._find(tree.nodes, "T002")
        node.loaded = False
        self.assertEqual(tree.lazy_load("T002"), 1)
        self.assertEqual(tree.lazy_load("T002"), 1)  # 重复不触发

    def test_ac2_tag_tree_empty_state(self) -> None:
        self.assertEqual(TagTree([]).render(), [])

    def test_ac2_tag_tree_no_permission(self) -> None:
        seen: list[str] = []
        tree = self._tree(can_view=False, on_select=seen.append)
        self.assertEqual(tree.render(), [])
        tree.select("T001")
        self.assertEqual(seen, [])


class TestAc2EditDrawer(unittest.TestCase):
    def _drawer(self, **kw: object) -> EditDrawer:
        return EditDrawer(DrawerProps(
            initial={"code": "T001", "name": "场地类型"},
            required=["code", "name"],
            **kw,
        ))

    def test_ac2_edit_drawer_form_prefill(self) -> None:
        d = self._drawer()
        self.assertEqual(d.form, {"code": "T001", "name": "场地类型"})

    def test_ac2_edit_drawer_validation(self) -> None:
        d = self._drawer()
        self.assertTrue(d.submit())
        d.form["name"] = ""
        self.assertFalse(d.submit())
        self.assertEqual(d.errors, ["name"])

    def test_ac2_edit_drawer_submit_payload(self) -> None:
        seen: list[dict[str, object]] = []
        d = self._drawer(on_save=seen.append)
        d.submit()
        self.assertEqual(seen, [{"code": "T001", "name": "场地类型"}])

    def test_ac2_edit_drawer_cancel_no_save(self) -> None:
        seen: list[dict[str, object]] = []
        d = self._drawer(on_save=seen.append)
        d.cancel()
        self.assertEqual(d.cancelled, 1)
        self.assertEqual(seen, [])
        self.assertEqual(d.saved, [])


class TestAc2ReviewQueue(unittest.TestCase):
    def _queue(self, **kw: object) -> ReviewQueue:
        return ReviewQueue([ReviewItem("T001", "场地类型"), ReviewItem("T002", "行业门类")], **kw)

    def test_ac2_review_queue_renders_rows(self) -> None:
        self.assertEqual(self._queue().render_rows(), ["T001", "T002"])

    def test_ac2_review_queue_batch_approve(self) -> None:
        q = self._queue()
        q.check("T001")
        q.check("T002")
        self.assertEqual(q.approve_checked(), ["T001", "T002"])

    def test_ac2_review_queue_reject_needs_reason(self) -> None:
        q = self._queue()
        q.check("T001")
        self.assertFalse(q.reject_checked(""))
        self.assertTrue(q.reject_checked("名称不规范"))
        self.assertEqual(q.rejected, ["T001"])

    def test_ac2_review_queue_hides_buttons_without_permission(self) -> None:
        q = self._queue(can_review=False)
        self.assertEqual(q.action_buttons(), [])
        self.assertEqual(q.approve_checked(), [])

    def test_ac2_review_queue_empty_state(self) -> None:
        self.assertEqual(ReviewQueue([]).render_rows(), [])


if __name__ == "__main__":
    unittest.main()
