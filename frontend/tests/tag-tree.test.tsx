/** AC-2 页面 1：标签树。与 Python tests/components/test_components.py 共享契约。 */
import React from 'react';
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { TagTreeMock, type TagNode } from '../src/mock-components';

const nodes: TagNode[] = [
  { code: 'T001', name: '场地类型', children: [{ code: 'T001-01', name: '会议空间' }] },
  { code: 'T002', name: '行业门类' },
];

describe('AC-2 标签树', () => {
  it('渲染层级节点', () => {
    render(<TagTreeMock nodes={nodes} />);
    expect(screen.getByText('场地类型')).toBeTruthy();
    expect(screen.getByText('行业门类')).toBeTruthy();
  });

  it('展开/收起子节点', () => {
    render(<TagTreeMock nodes={nodes} />);
    expect(screen.queryByText('会议空间')).toBeNull();
    fireEvent.click(screen.getByText('展开'));
    expect(screen.getByText('会议空间')).toBeTruthy();
  });

  it('选中节点触发回调', () => {
    const onSelect = vi.fn();
    render(<TagTreeMock nodes={nodes} onSelect={onSelect} />);
    fireEvent.click(screen.getByText('场地类型'));
    expect(onSelect).toHaveBeenCalledWith('T001');
  });

  it('空数据渲染空态', () => {
    render(<TagTreeMock nodes={[]} />);
    expect(screen.queryAllByRole('listitem')).toHaveLength(0);
  });

  it('无权限时不渲染节点', () => {
    render(<TagTreeMock nodes={nodes} canView={false} />);
    expect(screen.getByTestId('empty')).toBeTruthy();
  });
});
