/**
 * S2-WB 工作台组件 mock：真实环境替换为 @s2-wb/components 同名组件即可，
 * 测试断言的 props/回调契约不变。React 18 + TDesign 风格的最小实现。
 */
import React, { useState } from 'react';

export interface TagNode {
  code: string;
  name: string;
  children?: TagNode[];
  loaded?: boolean;
}

export function TagTreeMock({
  nodes,
  onSelect,
  canView = true,
}: {
  nodes: TagNode[];
  onSelect?: (code: string) => void;
  canView?: boolean;
}) {
  const [expanded, setExpanded] = useState<Set<string>>(new Set());
  if (!canView) return <div data-testid="empty">无权限</div>;
  return (
    <ul>
      {nodes.map((n) => (
        <li key={n.code}>
          <button onClick={() => onSelect?.(n.code)}>{n.name}</button>
          {n.children && (
            <button onClick={() => setExpanded((s) => {
              const next = new Set(s);
              next.has(n.code) ? next.delete(n.code) : next.add(n.code);
              return next;
            })}>展开</button>
          )}
          {expanded.has(n.code) && n.children && (
            <ul>{n.children.map((c) => <li key={c.code}>{c.name}</li>)}</ul>
          )}
        </li>
      ))}
    </ul>
  );
}

export function EditDrawerMock({
  initial,
  required,
  onSave,
  onCancel,
}: {
  initial: Record<string, string>;
  required: string[];
  onSave?: (data: Record<string, string>) => void;
  onCancel?: () => void;
}) {
  const [form, setForm] = useState(initial);
  const [errors, setErrors] = useState<string[]>([]);
  const submit = () => {
    const missing = required.filter((f) => !form[f]);
    setErrors(missing);
    if (!missing.length) onSave?.(form);
  };
  return (
    <div>
      {Object.keys(initial).map((k) => (
        <input key={k} aria-label={k} value={form[k]}
               onChange={(e) => setForm({ ...form, [k]: e.target.value })} />
      ))}
      <button onClick={submit}>保存</button>
      <button onClick={onCancel}>取消</button>
      {errors.length > 0 && <span data-testid="errors">{errors.join(',')}</span>}
    </div>
  );
}

export interface ReviewItem {
  code: string;
  name: string;
  status?: string;
}

export function ReviewQueueMock({
  items,
  canReview = true,
  onApprove,
  onReject,
}: {
  items: ReviewItem[];
  canReview?: boolean;
  onApprove?: (codes: string[]) => void;
  onReject?: (codes: string[], reason: string) => void;
}) {
  const [checked, setChecked] = useState<Set<string>>(new Set());
  return (
    <div>
      {items.map((i) => (
        <label key={i.code}>
          <input type="checkbox" aria-label={i.code}
                 onChange={() => setChecked((s) => {
                   const next = new Set(s);
                   next.has(i.code) ? next.delete(i.code) : next.add(i.code);
                   return next;
                 })} />
          {i.name}
        </label>
      ))}
      {canReview && (
        <>
          <button onClick={() => onApprove?.([...checked])}>通过</button>
          <button onClick={() => onReject?.([...checked], '名称不规范')}>驳回</button>
        </>
      )}
    </div>
  );
}
