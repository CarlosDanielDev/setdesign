// The 5 steps of the browser-polish loop, run in a real Chromium.
const { test, expect } = require('@playwright/test');
const polish = require('../../scripts/browser/polish.js');

const BAD = '/bad/index.html';
const open = async (page, state, target) => {
  await page.setViewportSize(polish.viewportFor(state));
  await page.goto(polish.urlFor(state, target));
  await page.waitForTimeout(800);
};

test.describe('browser-polish: the target app', () => {
  test('step 1: worst-case data does not break the layout', async ({ page }) => {
    for (const state of ['worst-case-text', 'worst-case-number', 'empty']) {
      await open(page, state);
      expect(await polish.findOverflows(page), state).toEqual([]);
    }
  });

  test('step 2: no layout shift on load', async ({ page }) => {
    await polish.installShiftObserver(page);
    await open(page, 'populated');
    expect(await polish.readShift(page)).toBeLessThanOrEqual(polish.MAX_SHIFT);
  });

  test('step 3: mobile has no overflow and no tiny targets', async ({ page }) => {
    for (const state of ['mobile', 'worst-case-text']) {
      await page.setViewportSize(polish.states.mobile_viewport);
      await page.goto(polish.urlFor(state));
      await page.waitForTimeout(500);
      expect(await polish.findOverflows(page), state).toEqual([]);
      expect(await polish.smallTargets(page), state).toEqual([]);
    }
  });

  test('step 4: animations are short and respect reduced motion', async ({ page }) => {
    await open(page, 'loading');
    expect(await polish.motionProblems(page)).toEqual([]);
    await page.emulateMedia({ reducedMotion: 'reduce' });
    expect(await polish.infiniteMotion(page)).toEqual([]);
  });

  test('step 5: visual edges are clean', async ({ page }) => {
    for (const state of ['worst-case-text', 'populated']) {
      await open(page, state);
      expect(await polish.edgeProblems(page), state).toEqual([]);
    }
  });
});

test.describe('selftest: each step catches the bad fixture', () => {
  test('step 1 and 5: overflow and clipped text', async ({ page }) => {
    await open(page, 'worst-case-text', BAD);
    expect((await polish.findOverflows(page)).length).toBeGreaterThan(0);
    expect((await polish.edgeProblems(page)).length).toBeGreaterThan(0);
  });

  test('step 2: layout shift', async ({ page }) => {
    await polish.installShiftObserver(page);
    await open(page, 'populated', BAD);
    expect(await polish.readShift(page)).toBeGreaterThan(polish.MAX_SHIFT);
  });

  test('step 3: tiny targets on mobile', async ({ page }) => {
    await page.setViewportSize(polish.states.mobile_viewport);
    await page.goto(polish.urlFor('mobile', BAD));
    await page.waitForTimeout(300);
    expect((await polish.smallTargets(page)).length).toBeGreaterThan(0);
  });

  test('step 4: long transition and endless animation', async ({ page }) => {
    await open(page, 'populated', BAD);
    expect((await polish.motionProblems(page)).length).toBeGreaterThan(0);
    await open(page, 'loading', BAD);
    await page.emulateMedia({ reducedMotion: 'reduce' });
    expect((await polish.infiniteMotion(page)).length).toBeGreaterThan(0);
  });
});
