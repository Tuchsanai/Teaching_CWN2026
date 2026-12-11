module.exports = {
  testDir: './e2e',
  workers: 1,
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:3450',
    viewport: { width: 1280, height: 800 },
    video: { mode: 'on', size: { width: 1280, height: 800 } },
  },
  reporter: [['list']],
};
