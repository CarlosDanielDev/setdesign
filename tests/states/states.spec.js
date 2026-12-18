// Gate `states-shot`: one screenshot per state; fails when a state is missing.
const fs = require('fs');
const path = require('path');
const { test, expect } = require('@playwright/test');
const polish = require('../../scripts/browser/polish.js');

const dir = process.env.SHOTS_DIR || path.join('design', 'shots');

test.describe('states-shot', () => {
  test.describe.configure({ mode: 'serial' });
  for (const state of polish.states.states) {
    test(`shot of state: ${state}`, async ({ page }) => {
      await page.setViewportSize(polish.viewportFor(state));
      await page.goto(polish.urlFor(state));
      await page.waitForTimeout(500);
      fs.mkdirSync(dir, { recursive: true });
      const file = polish.shotPath(state, dir);
      await page.screenshot({ path: file, fullPage: true });
      expect(fs.statSync(file).size).toBeGreaterThan(0);
    });
  }

  test('every required state has a screenshot', () => {
    const have = fs.existsSync(dir) ? fs.readdirSync(dir).map((f) => path.basename(f, '.png')) : [];
    expect(polish.missingStates(have)).toEqual([]);
  });

  test('a missing state is reported', () => {
    expect(polish.missingStates(['populated'])).toContain('empty');
    expect(polish.missingStates(polish.states.states)).toEqual([]);
  });
});
