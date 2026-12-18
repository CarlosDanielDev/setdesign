// Gate `worst-case`: long text or a huge number must not break the layout, measured in the browser.
const { test, expect } = require('@playwright/test');
const polish = require('../../scripts/browser/polish.js');

const BAD = '/bad/index.html';
const CASES = ['worst-case-text', 'worst-case-number'];

test.describe('worst-case: the target app', () => {
  for (const state of CASES) {
    for (const [label, viewport] of [['desktop', polish.states.desktop_viewport], ['mobile', polish.states.mobile_viewport]]) {
      test(`${state} on ${label} does not overflow`, async ({ page }) => {
        await page.setViewportSize(viewport);
        await page.goto(polish.urlFor(state));
        await page.waitForTimeout(300);
        expect(await polish.findOverflows(page)).toEqual([]);
      });
    }
  }
});

test.describe('selftest: the gate fails on the bad fixture', () => {
  for (const state of CASES) {
    test(`${state} is caught`, async ({ page }) => {
      await page.setViewportSize(polish.states.desktop_viewport);
      await page.goto(polish.urlFor(state, BAD));
      await page.waitForTimeout(300);
      expect((await polish.findOverflows(page)).length).toBeGreaterThan(0);
    });
  }
});
