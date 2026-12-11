module.exports = {
  testDir: 'e2e',
  testMatch: 'tc.spec.js',
  workers: 2,
  use: {
    baseURL: process.env.BASE_URL || 'http://127.0.0.1:3451',
    video: { mode: 'on', size: { width: 1100, height: 700 } },
    viewport: { width: 1100, height: 700 },
  },
  reporter: [['list'], ['json', { outputFile: 'test-results/results.json' }]],
};
