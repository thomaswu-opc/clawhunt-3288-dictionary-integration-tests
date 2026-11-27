/** AC-2 页面 3：复核队列。 */
import React from 'react';
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { ReviewQueueMock, type ReviewItem } from '../src/mock-components';

const items: ReviewItem[] = [
  { code: 'T001', name: '场地类型' },
  { code: 'T002', name: '行业门类' },
];

describe('AC-2 复核队列', () => {
  it('渲染列表行', () => {
    render(<ReviewQueueMock items={items} />);
    expect(screen.getByText('场地类型')).toBeTruthy();
    expect(screen.getByText('行业门类')).toBeTruthy();
  });

  it('批量勾选后通过', () => {
    const onApprove = vi.fn();
    render(<ReviewQueueMock items={items} onApprove={onApprove} />);
    fireEvent.click(screen.getByLabelText('T001'));
    fireEvent.click(screen.getByLabelText('T002'));
    fireEvent.click(screen.getByText('通过'));
    expect(onApprove).toHaveBeenCalledWith(['T001', 'T002']);
  });

  it('驳回带原因', () => {
    const onReject = vi.fn();
    render(<ReviewQueueMock items={items} onReject={onReject} />);
    fireEvent.click(screen.getByLabelText('T001'));
    fireEvent.click(screen.getByText('驳回'));
    expect(onReject).toHaveBeenCalledWith(['T001'], '名称不规范');
  });

  it('无权限时操作按钮隐藏', () => {
    render(<ReviewQueueMock items={items} canReview={false} />);
    expect(screen.queryByText('通过')).toBeNull();
    expect(screen.queryByText('驳回')).toBeNull();
  });

  it('空队列不报错', () => {
    render(<ReviewQueueMock items={[]} />);
    expect(screen.queryByLabelText('T001')).toBeNull();
  });
});
