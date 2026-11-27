"""三个页面的组件逻辑契约：与前端 Vitest 测试共享同一套 props/行为约定。

Python 侧验证逻辑层（可离线跑、可入 CI），frontend/ 侧用 Vitest 验证真实 React 渲染。
两层断言同一份契约：渲染数据、交互回调、反例行为。S2-WB 依赖用 mock 注入。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class TreeNode:
    code: str
    name: str
    children: list["TreeNode"] = field(default_factory=list)
    loaded: bool = True


class TagTree:
    """标签树：层级展开/收起、节点选中回调、懒加载。"""

    def __init__(self, nodes: list[TreeNode], on_select: Callable[[str], None] | None = None,
                 can_view: bool = True) -> None:
        self.nodes = nodes
        self.on_select = on_select
        self.can_view = can_view
        self.expanded: set[str] = set()
        self.selected: str | None = None
        self.load_calls: list[str] = []

    def render(self) -> list[str]:
        if not self.can_view:
            return []
        return [n.code for n in self.nodes]

    def toggle(self, code: str) -> None:
        self.expanded.add(code) if code not in self.expanded else self.expanded.discard(code)

    def select(self, code: str) -> None:
        if not self.can_view:
            return
        self.selected = code
        if self.on_select:
            self.on_select(code)

    def lazy_load(self, code: str) -> int:
        """懒加载：仅对未 loaded 节点触发，返回触发次数。"""
        node = self._find(self.nodes, code)
        if node and not node.loaded:
            self.load_calls.append(code)
            node.loaded = True  # 加载后标记，重复触发不再发请求
        return len(self.load_calls)

    @classmethod
    def _find(cls, nodes: list[TreeNode], code: str) -> TreeNode | None:
        for n in nodes:
            if n.code == code:
                return n
            found = cls._find(n.children, code)
            if found:
                return found
        return None


@dataclass
class DrawerProps:
    """编辑抽屉 props：S2-WB 表单组件 mock 的入参契约。"""

    initial: dict[str, Any]
    required: list[str]
    on_save: Callable[[dict[str, Any]], None] | None = None
    on_cancel: Callable[[], None] | None = None


class EditDrawer:
    """编辑抽屉：表单回填、必填校验、提交 payload、取消不保存。"""

    def __init__(self, props: DrawerProps) -> None:
        self.props = props
        self.form = dict(props.initial)
        self.saved: list[dict[str, Any]] = []
        self.cancelled = 0
        self.errors: list[str] = []

    def validate(self) -> bool:
        self.errors = [f for f in self.props.required if not self.form.get(f)]
        return not self.errors

    def submit(self) -> bool:
        if not self.validate():
            return False
        payload = dict(self.form)
        self.saved.append(payload)
        if self.props.on_save:
            self.props.on_save(payload)
        return True

    def cancel(self) -> None:
        self.cancelled += 1
        if self.props.on_cancel:
            self.props.on_cancel()


@dataclass
class ReviewItem:
    code: str
    name: str
    status: str = "pending"


class ReviewQueue:
    """复核队列：列表渲染、批量勾选、通过/驳回回调、无权限隐藏操作。"""

    def __init__(self, items: list[ReviewItem], can_review: bool = True) -> None:
        self.items = items
        self.can_review = can_review
        self.checked: set[str] = set()
        self.approved: list[str] = []
        self.rejected: list[str] = []

    def render_rows(self) -> list[str]:
        return [i.code for i in self.items]

    def action_buttons(self) -> list[str]:
        return ["通过", "驳回"] if self.can_review else []

    def check(self, code: str) -> None:
        self.checked.add(code)

    def approve_checked(self) -> list[str]:
        if not self.can_review:
            return []
        self.approved.extend(sorted(self.checked))
        return self.approved

    def reject_checked(self, reason: str) -> bool:
        if not self.can_review or not reason.strip():
            return False
        self.rejected.extend(sorted(self.checked))
        return True
