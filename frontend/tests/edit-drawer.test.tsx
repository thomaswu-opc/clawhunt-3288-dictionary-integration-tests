/** AC-2 页面 2：编辑抽屉。 */
import React from 'react';
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { EditDrawerMock } from '../src/mock-components';

const initial = { code: 'T001', name: '场地类型' };

describe('AC-2 编辑抽屉', () => {
  it('表单回填初值', () => {
    render(<EditDrawerMock initial={initial} required={['code', 'name']} />);
    expect((screen.getByLabelText('code') as HTMLInputElement).value).toBe('T001');
  });

  it('必填校验失败不提交', () => {
    const onSave = vi.fn();
    render(<EditDrawerMock initial={initial} required={['code', 'name']} onSave={onSave} />);
    fireEvent.change(screen.getByLabelText('name'), { target: { value: '' } });
    fireEvent.click(screen.getByText('保存'));
    expect(onSave).not.toHaveBeenCalled();
    expect(screen.getByTestId('errors').textContent).toContain('name');
  });

  it('提交正确 payload', () => {
    const onSave = vi.fn();
    render(<EditDrawerMock initial={initial} required={['code', 'name']} onSave={onSave} />);
    fireEvent.click(screen.getByText('保存'));
    expect(onSave).toHaveBeenCalledWith(initial);
  });

  it('取消不触发保存', () => {
    const onSave = vi.fn();
    const onCancel = vi.fn();
    render(<EditDrawerMock initial={initial} required={['code', 'name']} onSave={onSave} onCancel={onCancel} />);
    fireEvent.click(screen.getByText('取消'));
    expect(onCancel).toHaveBeenCalled();
    expect(onSave).not.toHaveBeenCalled();
  });
});
