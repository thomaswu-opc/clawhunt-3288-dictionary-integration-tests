# 字典中心接口与页面集成测试 · S2-TAX-025

对应工单 #3288。为字典与标签中心提供**集成测试 + 组件测试 + CI 配置**：
6 环节完整流程、三个页面组件测试、CI 5 分钟实测报告。全部使用虚构字典与临时库，
不含真实个人信息或企业信息。

## 1. 两层测试结构（重要）

| 层 | 位置 | 框架 | 验证什么 | 门禁 |
|---|---|---|---|---|
| 逻辑契约层 | `tests/`（Python） | pytest / unittest（零第三方） | 六环节流程行为、三组件 props/回调契约、CI 预算 | `test_ac1_*` / `test_ac2_*` / `test_ac3_*` |
| 真实渲染层 | `frontend/`（React + TS） | Vitest + Testing Library | 三页面组件真实 DOM 渲染与交互 | 与上层共享同一份 props/回调约定 |

两层不是重复：Python 层可在无 Node 环境离线跑、可直接入验收门禁；前端层兑现
description 指定技术栈（React + TypeScript + TDesign）。**同一份断言契约**写在
`dictionary_center/components.py` 的 docstring 与 `frontend/src/mock-components.tsx` 的注释里，
改契约必须同时改两层。

## 2. 目录

```
dictionary_center/models.py       Tag / TempDB / FakeReadonlyAPI（虚构字典 + 软删除）
dictionary_center/workflow.py     六环节流程 + 断言记录 + 报告渲染
dictionary_center/components.py   三组件逻辑契约（TagTree / EditDrawer / ReviewQueue）
tests/test_integration_flow.py    AC-1 六环节（test_ac1_*）
tests/components/test_components.py  AC-2 三组件（test_ac2_*）
tests/test_ci_budget.py           AC-3 CI 预算（test_ac3_*）
frontend/src/mock-components.tsx  S2-WB 组件 mock（对接点）
frontend/tests/*.test.tsx         三页面 Vitest 测试
run_ci_report.py                  生成 evidence/ci-timing.md（真实测量）
ci.yml                            CI 配置（并行 job + 300s 阈值）
evidence/                         四份原始证据
```

## 3. 复现

```bash
# 逻辑契约层（零第三方依赖，unittest 也可跑）
python -m pytest tests/ -q
python -m unittest discover -s tests -t . -v

# 真实渲染层（需 Node 20+）
cd frontend && npm ci && npx vitest run

# 重新生成耗时报告
python run_ci_report.py
```

实测：Python 链 **1.1s**、前端链 **4.1s**、关键路径 **4.07s**（阈值 300s）。

## 4. 三条 AC 与产物对照

| AC | 产出 | 证据 |
|---|---|---|
| AC-1 六环节流程通过 | `dictionary_center/workflow.py` + `tests/test_integration_flow.py` | `evidence/flow-assertions.md`（25 断言 + 耗时）、`evidence/flow-assertions.txt` |
| AC-2 三页面组件测试 | `tests/components/test_components.py` + `frontend/tests/*.test.tsx` | `evidence/component-tests.txt`、`evidence/vitest.txt` |
| AC-3 CI ≤ 5 分钟 | `ci.yml` + `tests/test_ci_budget.py` | `evidence/ci-timing.md`（逐环节耗时）、`evidence/ci-run.txt`、`evidence/gate.txt` |

## 5. 依赖与对接点（S2-WB mock 先行）

**需要**：Python 3.11+；Node 20+（仅前端层）。CI 中 pytest 与 npm 依赖由 `ci.yml` 安装。

**不需要**：S2-WB 真实框架、客户真实字典与真实数据、任何向境外发送数据的 SDK。

**对接点**：
- 后端流程：`TempDB` 换成真实仓储（源侧 loader 返回 `Tag` 列表），`FakeReadonlyAPI` 换成小程序只读接口客户端；`workflow.py` 的六环节逻辑一行不改。
- 前端组件：`frontend/src/mock-components.tsx` 的三个 mock 换成 `@s2-wb/components` 同名组件，props/回调签名不变；`frontend/tests/*.test.tsx` 的断言原样复用。

## 6. 范围与边界

**含盖**：6 环节集成测试、3 页面组件测试（双层）、CI 配置与实测耗时报告、四份证据。

**排除项**：标签中心业务接口实现（S2-TAX-002）、字典数据模型与迁移（S2-TAX-001）、事件发布（S2-TAX-024）、真实工作台框架改造。

**修订边界**：三条验收标准范围内缺陷免费修订，2 轮内完成；新增页面或新增环节另议。
