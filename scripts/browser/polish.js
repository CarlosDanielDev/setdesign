// Measurements for the setdesign phase 4 gates. Each function runs in the page of a real browser
// (Playwright `page`) and returns a list of problems; an empty list means the step passes.
// Playwright API used: page.evaluate, page.addInitScript, page.emulateMedia, page.setViewportSize.
const path = require('path');
const states = require('./states.json');

const MAX_SHIFT = 0.1; // cumulative layout shift; 0.1 is the "good" ceiling of the web-vitals guidance
const MIN_TARGET = 24; // px, WCAG 2.2 minimum target size
const MAX_MS = 1000; // longest transition or animation before it feels slow

function targetPath() {
  return process.env.TARGET_PATH || (process.env.BASE_URL ? '/' : '/good/index.html');
}

// STATE_URL is a template such as "/orders?state={state}"; the default adds ?state=<name> to the target.
function urlFor(state, target) {
  const template = target ? `${target}?state={state}` : process.env.STATE_URL || `${targetPath()}?state={state}`;
  return template.replace('{state}', encodeURIComponent(state));
}

function viewportFor(state) {
  return state === 'mobile' ? states.mobile_viewport : states.desktop_viewport;
}

function shotPath(state, dir) {
  return path.join(dir, `${state}.png`);
}

function missingStates(have) {
  return states.states.filter((s) => !have.includes(s));
}

async function installShiftObserver(page) {
  await page.addInitScript(() => {
    window.__shift = 0;
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) if (!e.hadRecentInput) window.__shift += e.value;
    }).observe({ type: 'layout-shift', buffered: true });
  });
}

async function readShift(page) {
  return page.evaluate(() => window.__shift || 0);
}

// Content wider than its box, or than the viewport (long text, huge numbers).
async function findOverflows(page) {
  return page.evaluate(() => {
    const out = [];
    const label = (el) => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '');
    const root = document.documentElement;
    if (root.scrollWidth > window.innerWidth + 1) out.push({ el: 'document', reason: 'horizontal scroll' });
    for (const el of document.body.querySelectorAll('*')) {
      const cs = getComputedStyle(el);
      if (el.clientWidth === 0 || cs.overflowX === 'auto' || cs.overflowX === 'scroll') continue;
      if (el.scrollWidth > el.clientWidth + 1 && cs.overflowX === 'visible') out.push({ el: label(el), reason: 'content wider than its box' });
    }
    return out;
  });
}

// Text clipped without an ellipsis, or boxes cut by the viewport edge.
async function edgeProblems(page) {
  return page.evaluate(() => {
    const out = [];
    const label = (el) => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '');
    for (const el of document.body.querySelectorAll('*')) {
      const cs = getComputedStyle(el);
      if (el.clientWidth > 0 && cs.overflowX === 'hidden' && el.scrollWidth > el.clientWidth + 1 && cs.textOverflow !== 'ellipsis') {
        out.push({ el: label(el), reason: 'text clipped without ellipsis' });
      }
      const r = el.getBoundingClientRect();
      if (r.width > 0 && (r.right > window.innerWidth + 1 || r.left < -1) && cs.position !== 'fixed') {
        out.push({ el: label(el), reason: 'box cut by the viewport edge' });
      }
    }
    return out;
  });
}

async function smallTargets(page, min = MIN_TARGET) {
  return page.evaluate((m) => {
    const out = [];
    for (const el of document.querySelectorAll('a[href],button,input,select,textarea,[role="button"]')) {
      const r = el.getBoundingClientRect();
      if (r.width > 0 && (r.width < m || r.height < m)) out.push({ el: el.tagName.toLowerCase(), size: `${Math.round(r.width)}x${Math.round(r.height)}` });
    }
    return out;
  }, min);
}

const seconds = (list) => list.split(',').map((v) => (v.trim().endsWith('ms') ? parseFloat(v) : parseFloat(v) * 1000));

// Transitions, and finite animations, longer than MAX_MS.
async function motionProblems(page) {
  const toMs = seconds.toString();
  return page.evaluate(({ max, fn }) => {
    const secs = new Function('return ' + fn)();
    const out = [];
    for (const el of document.querySelectorAll('*')) {
      const cs = getComputedStyle(el);
      const loops = cs.animationIterationCount === 'infinite'; // a slow endless loader is not a slow response
      const longest = Math.max(...secs(cs.transitionDuration), ...(loops ? [0] : secs(cs.animationDuration)));
      if (longest > max) out.push({ el: el.tagName.toLowerCase(), ms: longest });
    }
    return out;
  }, { max: MAX_MS, fn: toMs });
}

// Endless animations that keep running when the user asked for reduced motion.
async function infiniteMotion(page) {
  return page.evaluate(() => {
    const out = [];
    for (const el of document.querySelectorAll('*')) {
      const cs = getComputedStyle(el);
      if (cs.animationName !== 'none' && cs.animationIterationCount === 'infinite' && parseFloat(cs.animationDuration) > 0) {
        out.push({ el: el.tagName.toLowerCase(), animation: cs.animationName });
      }
    }
    return out;
  });
}

module.exports = {
  states, MAX_SHIFT, MIN_TARGET, MAX_MS,
  urlFor, viewportFor, shotPath, missingStates,
  installShiftObserver, readShift, findOverflows, edgeProblems, smallTargets, motionProblems, infiniteMotion,
};
