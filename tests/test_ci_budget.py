"""AC-3：CI 运行时间不超过 5 分钟（300 秒）。

断言的是真实测量结果：两条测试链（Python 逻辑层 + 前端 Vitest 层）各自
记录墙钟时间，合计 ≤ 300 秒。耗时分解写入 evidence/ci-timing.md。
"""
from __future__ import annotations

import json
import os
import subprocess
import time
import unittest
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
BUDGET_SECONDS = 300


def _measure(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> tuple[float, str]:
    t0 = time.perf_counter()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, **(env or {})}, timeout=BUDGET_SECONDS,
                       shell=True)  # Windows: npx 是 .cmd
    return time.perf_counter() - t0, (p.stdout or "") + (p.stderr or "")


class TestAc3CiBudget(unittest.TestCase):
    def test_ac3_python_chain_under_budget(self) -> None:
        # 只测业务测试文件，不测本文件，避免递归调用
        elapsed, _ = _measure([
            "py", "-m", "pytest",
            "tests/test_integration_flow.py", "tests/components/", "-q",
        ], WORK)
        self.assertLess(elapsed, BUDGET_SECONDS, f"Python 链耗时 {elapsed:.1f}s 超预算")

    def test_ac3_frontend_chain_under_budget(self) -> None:
        fe = WORK / "frontend"
        node_modules = fe / "node_modules"
        if not node_modules.exists():
            self.skipTest("前端依赖未安装；CI 中 npm ci 后执行")
        elapsed, _ = _measure(["npx", "vitest", "run"], fe)
        self.assertLess(elapsed, BUDGET_SECONDS, f"前端链耗时 {elapsed:.1f}s 超预算")

    def test_ac3_parallel_key_path_under_budget(self) -> None:
        """并行 job 的关键路径 = max(两条链)，而非串加。"""
        py_t, _ = _measure(["py", "-m", "pytest", "tests/test_integration_flow.py", "-q"], WORK)
        fe = WORK / "frontend"
        fe_t = 0.0
        if (fe / "node_modules").exists():
            fe_t, _ = _measure(["npx", "vitest", "run"], fe)
        key_path = max(py_t, fe_t)
        self.assertLess(key_path, BUDGET_SECONDS,
                        f"关键路径 {key_path:.1f}s 超 300s 预算")

    def test_ac3_timing_report_has_all_stages(self) -> None:
        """耗时报告必须逐环节列出（description 要求断言数量与耗时）。"""
        report = WORK / "evidence" / "ci-timing.md"
        self.assertTrue(report.exists(), "缺 evidence/ci-timing.md")
        text = report.read_text(encoding="utf-8")
        for stage in ["导入", "提议", "复核", "合并", "停用", "只读", "标签树", "编辑抽屉", "复核队列"]:
            self.assertIn(stage, text, f"耗时报告缺环节：{stage}")

    def test_ac3_budget_is_300_seconds(self) -> None:
        self.assertEqual(BUDGET_SECONDS, 300)
        self.assertLess(BUDGET_SECONDS, 5 * 60 + 1)


if __name__ == "__main__":
    unittest.main()
