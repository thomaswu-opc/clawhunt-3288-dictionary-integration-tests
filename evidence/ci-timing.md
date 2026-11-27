# AC-3 CI 耗时分解（实测）

- 阈值：300 秒（5 分钟）；关键路径 = max(并行 job)，非串加
- Python 逻辑链：1.106 s
- 前端 Vitest 链：4.072 s
- **关键路径：4.072 s → PASS**

## 六环节断言与耗时（对应 AC-1 / description 报告要求）

| 环节 | 断言数 | 耗时(ms) |
|---|---:|---:|
| 1. 导入初稿 | 5 | 0.058 |
| 2. 提议新标签 | 3 | 0.010 |
| 3. 复核通过 | 4 | 0.049 |
| 4. 修改别名 | 3 | 0.008 |
| 5. 合并 | 6 | 0.026 |
| 6. 停用与只读读取 | 4 | 0.023 |
| **合计** | **25** | **0.174** |

## 三页面组件测试（对应 AC-2）

| 页面 | 断言数 | 框架 |
|---|---:|---|
| 标签树 | 5 | Vitest + Testing Library |
| 编辑抽屉 | 4 | Vitest + Testing Library |
| 复核队列 | 5 | Vitest + Testing Library |

## 达标手段

1. 临时库用内存模式（`TempDB`），无建库/迁移开销；
2. Python 链与前端链为 CI 并行 job，关键路径取最大值；
3. 前端只跑三条 AC 涉及的三个页面，无额外端到端场景。

## 原始输出

```text
.......................                                                  [100%]
23 passed in 0.05s
--- frontend ---
[1m[7m[36m RUN [39m[27m[22m [36mv2.1.9 [39m[90mE:/ClawHunt/acceptance/3288/work/frontend[39m

 [32m✓[39m tests/review-queue.test.tsx [2m([22m[2m5 tests[22m[2m)[22m[90m 56[2mms[22m[39m
 [32m✓[39m tests/edit-drawer.test.tsx [2m([22m[2m4 tests[22m[2m)[22m[90m 12[2mms[22m[39m
 [32m✓[39m tests/tag-tree.test.tsx [2m([22m[2m5 tests[22m[2m)[22m[90m 10[2mms[22m[39m

[2m Test Files [22m [1m[32m3 passed[39m[22m[90m (3)[39m
[2m      Tests [22m [1m[32m14 passed[39m[22m[90m (14)[39m
[2m   Start at [22m 00:14:00
[2m   Duration [22m 1.63s[2m (transform 59ms, setup 239ms, collect 65ms, tests 78ms, environment 884ms, prepare 99ms)[22m

[33mThe CJS build of Vite's Node API is deprecated. See https://vite.dev/guide/troubleshooting.html#vite-cjs-node-api-deprecated for more details.[39m
```
