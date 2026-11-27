/** 每个用例后卸载组件，避免 singleFork 模式下 DOM 残留导致多元素匹配。 */
import { cleanup } from '@testing-library/react';
import { afterEach } from 'vitest';

afterEach(() => cleanup());
