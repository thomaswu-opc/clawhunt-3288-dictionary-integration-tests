import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    include: ['tests/**/*.test.tsx'],
    setupFiles: ['tests/setup.ts'],
    // 沙箱/受限 CI 环境用 forks 单进程，避免 worker 临时目录 EPERM
    pool: 'forks',
    poolOptions: { forks: { singleFork: true } },
  },
});
