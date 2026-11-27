# AC-1 六环节断言与耗时表

| 环节 | 断言数 | 耗时(ms) | 反例覆盖 |
|---|---:|---:|---|
| 1. 导入初稿 | 5 | 0.058 | 见 test test_ac1_step1_import |
| 2. 提议新标签 | 3 | 0.010 | 见 test test_ac1_step2_propose |
| 3. 复核通过 | 4 | 0.049 | 见 test test_ac1_step3_review |
| 4. 修改别名 | 3 | 0.008 | 见 test test_ac1_step4_alias |
| 5. 合并 | 6 | 0.026 | 见 test test_ac1_step5_merge |
| 6. 停用与只读读取 | 4 | 0.023 | 见 test test_ac1_step6_deprecate_read |
| **合计** | **25** | **0.174** | |

逐条断言（actual / expected）：

## 1. 导入初稿（5 条）
- 导入行数: `3` / 预期 `3`
- 首条含 UUID: `32` / 预期 `32`
- org_id 落库: `'ORG-001'` / 预期 `'ORG-001'`
- deleted_at 为空: `None` / 预期 `None`
- 重复导入被拒: `True` / 预期 `True`

## 2. 提议新标签（3 条）
- 提议状态: `'pending'` / 预期 `'pending'`
- 提议人落库: `'reviewer-01'` / 预期 `'reviewer-01'`
- 无权限提议被拒: `True` / 预期 `True`

## 3. 复核通过（4 条）
- 复核前不可见: `None` / 预期 `None`
- 复核后状态: `'active'` / 预期 `'active'`
- 版本 +1: `2` / 预期 `2`
- 复核后可见: `True` / 预期 `True`

## 4. 修改别名（3 条）
- 别名数量: `2` / 预期 `2`
- 别名唯一（无重复）: `5` / 预期 `5`
- 冲突别名被拒: `True` / 预期 `True`

## 5. 合并（6 条）
- 引用 DOC-001 待迁移: `True` / 预期 `True`
- 引用 DOC-002 待迁移: `True` / 预期 `True`
- 源软删除: `True` / 预期 `True`
- 源状态: `'deprecated'` / 预期 `'deprecated'`
- 源不可见: `None` / 预期 `None`
- 目标可见: `True` / 预期 `True`

## 6. 停用与只读读取（4 条）
- 停用后不可见: `None` / 预期 `None`
- 未停用可读: `True` / 预期 `True`
- 只读列表仅 active: `True` / 预期 `True`
- 只读列表不含停用: `True` / 预期 `True`
