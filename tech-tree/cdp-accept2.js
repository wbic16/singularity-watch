"use strict";
// Real-browser acceptance for the tech-tree era jumps (EE 1553+),
// extended for the prehistory tree (EE 1951, task
// 30.10.8/12.10.16/10.11.15): eras are iterated from layout.json
// (all ten, in depth order), the fit check asserts the WHOLE
// extended plane (fire at depth 0 to kardashev-2 at depth max) is
// inside the frame, the 1:1 regression reads the page's own
// FIRST_TILE (now controlled-fire), and a traversal block walks
// the prehistory -> branch -> Era I critical path through the
// page's own DATA and selectNode machinery.
// Drives headless Chromium over CDP with REAL input events and
// asserts the settled camera against the framing intent computed
// independently in Node from layout.json (ground truth), not from
// the page's own functions. Exit code 0 iff every assertion passes.
// Usage: node cdp-accept.js <url> <layout.json> [w] [h]
const http = require('http');
const fs = require('fs');
const URL_ = process.argv[2];
const LAYOUT_PATH = process.argv[3];
const WIN_W = parseInt(process.argv[4] || '1920', 10);
const WIN_H = parseInt(process.argv[5] || '1048', 10);
const PORT = parseInt(process.env.CDP_PORT || '9333', 10);

const L = JSON.parse(fs.readFileSync(LAYOUT_PATH, 'utf8'));
const WORLD = L.world, MET = L.metrics;
const RECT = {};
for (const [id, t] of Object.entries(L.tiles)) {
  const r = RECT[t.era] || (RECT[t.era] =
    { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity });
  r.x0 = Math.min(r.x0, t.x); r.y0 = Math.min(r.y0, t.y);
  r.x1 = Math.max(r.x1, t.x + MET.tileW); r.y1 = Math.max(r.y1, t.y + MET.tileH);
}
const PAD = 28, JUMP_MIN = 0.6, VPMIN = 0.1, VPMAX = 2.5;
function clampCam(c, vw, vh) {
  const o = { s: Math.min(VPMAX, Math.max(VPMIN, c.s)), tx: c.tx, ty: c.ty };
  const sw = WORLD.w * o.s, sh = WORLD.h * o.s;
  o.tx = Math.min(vw - 100, Math.max(100 - sw, o.tx));
  o.ty = Math.min(vh - 100, Math.max(100 - sh, o.ty));
  return o;
}
function intent(R, vw, vh) {
  const sW = (vw - 2 * PAD) / (R.x1 - R.x0);
  let s = Math.min(sW, (vh - 2 * PAD) / (R.y1 - R.y0));
  s = Math.min(1, Math.max(VPMIN, s));
  const sFloor = Math.min(JUMP_MIN, sW);
  if (s < sFloor) s = sFloor;
  const cx = (R.x0 + R.x1) / 2, cy = (R.y0 + R.y1) / 2;
  for (let i = 0; i < 24; i++) {
    const cand = { s, tx: vw / 2 - cx * s, ty: vh / 2 - cy * s };
    const cl = clampCam(cand, vw, vh);
    if (cl.s === cand.s && cl.tx === cand.tx && cl.ty === cand.ty) break;
    if (s <= VPMIN) break;
    s *= 0.98;
  }
  return { s, tx: vw / 2 - cx * s, ty: vh / 2 - cy * s };
}
function fitIntent(vw, vh) {
  // The page clamps every camera to [VPMIN, VPMAX] (clampCam); with
  // the extended 11,812-wide plane, small-window fit now reaches
  // that floor (raw fit 0.0991 at 1186px wide -> settled 0.1000).
  // The intent must model the clamp, as it models it for era jumps:
  // at the floor the plane still frames whole (asserted separately
  // by the containment check in the fit block).
  // fitCam centers with the RAW fit scale, then clampCam clamps
  // only the scale (tx/ty stay, being in bounds) — replicate both
  // steps: at 1186px wide the raw fit is 0.09905, so the settled
  // camera is s=0.1000 with the centering of s=0.09905.
  const sr = Math.min((vw - 16) / WORLD.w, (vh - 16) / WORLD.h);
  const s = Math.min(VPMAX, Math.max(VPMIN, sr));
  return { s, tx: (vw - WORLD.w * sr) / 2, ty: (vh - WORLD.h * sr) / 2 };
}

function getJSON(path) {
  return new Promise((resolve, reject) => {
    http.get({ host: '127.0.0.1', port: PORT, path }, res => {
      let d = '';
      res.on('data', c => (d += c));
      res.on('end', () => { try { resolve(JSON.parse(d)); } catch (e) { reject(e); } });
    }).on('error', reject);
  });
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
let fails = 0;
function ok(cond, label, extra) {
  console.log((cond ? 'PASS' : 'FAIL') + '  ' + label + (extra ? '  [' + extra + ']' : ''));
  if (!cond) fails++;
}
const close = (a, b, tol) => Math.abs(a - b) <= tol;

async function main() {
  const ver = await getJSON('/json/version');
  const ws = new WebSocket(ver.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let nextId = 1;
  const pending = new Map();
  const events = [];
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method) events.push(m);
  };
  function send(method, params, sessionId) {
    const id = nextId++;
    return new Promise(resolve => {
      pending.set(id, resolve);
      ws.send(JSON.stringify({ id, method, params: params || {}, sessionId }));
    });
  }
  const tgt = await send('Target.createTarget', { url: 'about:blank' });
  const att = await send('Target.attachToTarget', { targetId: tgt.result.targetId, flatten: true });
  const sid = att.result.sessionId;
  const S = (m, p) => send(m, p, sid);
  await S('Page.enable');
  await S('Runtime.enable');
  await S('Page.navigate', { url: URL_ });
  for (let i = 0; i < 40; i++) {
    await sleep(250);
    const r = await S('Runtime.evaluate',
      { expression: 'typeof vp !== "undefined" && vp && vp.fitted', returnByValue: true });
    if (r.result && r.result.result && r.result.result.value === true) break;
  }
  await sleep(1500);   // let the claims fetch + banner settle before clicking
  async function evl(expr) {
    const r = await S('Runtime.evaluate',
      { expression: expr, returnByValue: true, awaitPromise: true });
    const res = r.result && r.result.result;
    if (res && res.subtype === 'error') throw new Error(res.description);
    return res ? res.value : undefined;
  }
  async function realClick(sel) {
    // Measure + hit-test + dispatch, retrying while the point does
    // not hit the target: the page's late claims banner can shift
    // layout between measuring and dispatching (a miss cost one
    // era-1 click in the first live 1920x985 run — camera stayed
    // at the initial fit, no exception, exactly a click that
    // never landed).
    for (let attempt = 0; attempt < 4; attempt++) {
      const pt = await evl(`(function () {
        var b = document.querySelector('${sel}');
        if (!b) return null;
        b.scrollIntoView({ block: 'center' });
        var r = b.getBoundingClientRect();
        return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
      })()`);
      if (!pt) throw new Error('no element ' + sel);
      await sleep(150);
      const hit = await evl(`(function () {
        var b = document.querySelector('${sel}');
        var e = document.elementFromPoint(${pt.x}, ${pt.y});
        return e === b || (e && b.contains(e));
      })()`);
      if (!hit) continue;
      await S('Input.dispatchMouseEvent', { type: 'mouseMoved', x: pt.x, y: pt.y });
      await S('Input.dispatchMouseEvent', { type: 'mousePressed', x: pt.x, y: pt.y, button: 'left', clickCount: 1 });
      await S('Input.dispatchMouseEvent', { type: 'mouseReleased', x: pt.x, y: pt.y, button: 'left', clickCount: 1 });
      return;
    }
    throw new Error('click never hit ' + sel);
  }
  const camState = () => evl(`({
    cam: vp.cam, vw: vp.el.clientWidth, vh: vp.el.clientHeight,
    computed: getComputedStyle(vp.world).transform,
    lit: Array.from(document.querySelectorAll('.eratab.on')).map(b => b.getAttribute('data-era-jump') || 'fit')
  })`);
  function checkCam(st, exp, label) {
    ok(close(st.cam.s, exp.s, 1e-6) && close(st.cam.tx, exp.tx, 0.01) && close(st.cam.ty, exp.ty, 0.01),
      label + ': settled camera == intent',
      `s=${st.cam.s.toFixed(4)}/${exp.s.toFixed(4)} tx=${st.cam.tx.toFixed(1)}/${exp.tx.toFixed(1)} ty=${st.cam.ty.toFixed(1)}/${exp.ty.toFixed(1)}`);
    const m = /matrix\(([^)]+)\)/.exec(st.computed);
    if (m) {
      const p = m[1].split(',').map(Number);
      ok(close(p[0], st.cam.s, 0.001) && close(p[4], st.cam.tx, 0.02) && close(p[5], st.cam.ty, 0.02),
        label + ': rendered transform == camera object');
    } else ok(false, label + ': computed transform parse', st.computed);
  }

  const size = await evl(`[vp.el.clientWidth, vp.el.clientHeight]`);
  console.log(`# acceptance @ window ${WIN_W}x${WIN_H}, viewport ${size[0]}x${size[1]}, url ${URL_}`);
  const inner = await evl(`[window.innerWidth, window.innerHeight]`);
  ok(Math.abs(inner[0] - WIN_W) <= 20 && Math.abs(inner[1] - WIN_H) <= 20,
    'browser geometry actually applied', `inner=${inner[0]}x${inner[1]} vs window ${WIN_W}x${WIN_H}`);
  const [vw, vh] = size;

  const ERA_ORDER = Object.keys(L.eras).sort(
    (a, b) => L.eras[a].min_depth - L.eras[b].min_depth);
  for (const era of ERA_ORDER) {
    await realClick(`[data-era-jump="${era}"]`);
    await sleep(1200);
    const st = await camState();
    const R = RECT[era], exp = intent(R, vw, vh);
    ok(st.lit.length === 1 && st.lit[0] === era, era + ': highlight lit');
    checkCam(st, exp, era);
    const mL = R.x0 * st.cam.s + st.cam.tx, mR = vw - (R.x1 * st.cam.s + st.cam.tx);
    ok(mL >= PAD - 0.7 && mR >= PAD - 0.7, era + ': column span inside frame, padded',
      `L=${mL.toFixed(1)} R=${mR.toFixed(1)}`);
    const cyErr = Math.abs((R.y0 + R.y1) / 2 * st.cam.s + st.cam.ty - vh / 2);
    ok(cyErr <= 0.7, era + ': extent vertically centered', `err=${cyErr.toFixed(2)}px`);
    const sFit = Math.min((vw - 2 * PAD) / (R.x1 - R.x0), (vh - 2 * PAD) / (R.y1 - R.y0));
    if (exp.s <= sFit + 1e-9) {   // floor not binding: whole extent must fit
      const mT = R.y0 * st.cam.s + st.cam.ty, mB = vh - (R.y1 * st.cam.s + st.cam.ty);
      ok(mT >= PAD - 0.7 && mB >= PAD - 0.7, era + ': full extent inside (floor not binding)',
        `T=${mT.toFixed(1)} B=${mB.toFixed(1)}`);
    }
    if (vw >= 1500) {
      // Readability proxy: 175px at the JUMP_MIN floor (the EE 1553
      // calibration). A WIDE era whose width fit binds below
      // JUMP_MIN (era-b: 10 depth columns) lands at that width fit
      // by design — its floor is min(JUMP_MIN, width fit) — so the
      // proxy relaxes to 160px there; both are ~4x the whole-plan
      // fit tile height, which is the failure this check exists to
      // catch. Era-b's measured value is recorded in SHIP-RECORD.
      const minTile = exp.s >= JUMP_MIN - 1e-9 ? 175 : 160;
      ok(MET.tileH * st.cam.s >= minTile, era + ': tiles at readable scale',
        `tile screen height=${(MET.tileH * st.cam.s).toFixed(0)}px (min ${minTile})`);
    }
  }

  // rapid sequence II -> II -> III
  await realClick('[data-era-jump="era-2"]');
  await realClick('[data-era-jump="era-2"]');
  await realClick('[data-era-jump="era-3"]');
  await sleep(1200);
  {
    const st = await camState();
    ok(st.lit.length === 1 && st.lit[0] === 'era-3', 'rapid II,II,III: era-3 lit');
    checkCam(st, intent(RECT['era-3'], vw, vh), 'rapid II,II,III');
  }
  // fit regression + whole extended plane inside the frame
  await realClick('[data-plan-fit]');
  await sleep(1200);
  {
    const st = await camState();
    ok(st.lit.length === 1 && st.lit[0] === 'fit', 'fit: highlight lit');
    checkCam(st, fitIntent(vw, vh), 'fit');
    const ext = await evl(`(function () {
      var v = vp.el.getBoundingClientRect();
      function rel(id) {
        var t = document.getElementById('node-' + id).getBoundingClientRect();
        return { l: t.left - v.left, r: t.right - v.left,
                 tp: t.top - v.top, bt: t.bottom - v.top };
      }
      return { fire: rel('controlled-fire'), k2: rel('kardashev-2'),
               vw: v.width, vh: v.height };
    })()`);
    ok(ext.fire.l >= -1 && ext.fire.tp >= -1 && ext.k2.r <= ext.vw + 1 &&
       ext.k2.bt <= ext.vh + 1,
       'fit: entire extended plane framed (fire tile and endpoint tile inside)',
       `fire L=${ext.fire.l.toFixed(0)} T=${ext.fire.tp.toFixed(0)}; ` +
       `k2 R=${ext.k2.r.toFixed(0)}/${ext.vw} B=${ext.k2.bt.toFixed(0)}/${ext.vh}`);
  }
  // 1:1 regression: viewport reset button centers the first tile at s=1
  await realClick('[data-vp="reset"]');
  await sleep(1200);
  {
    const st = await camState();
    ok(close(st.cam.s, 1, 1e-9), '1:1: scale is 1', `s=${st.cam.s}`);
    const ft = await evl(`({ id: FIRST_TILE, era: LAYOUT[FIRST_TILE].era })`);
    ok(ft.id === 'controlled-fire', '1:1: first tile is controlled-fire (depth 0 root)',
       `FIRST_TILE=${ft.id}`);
    ok(st.lit.length === 1 && st.lit[0] === ft.era, '1:1: first tile era lit',
       `lit=${st.lit[0]} want=${ft.era}`);
    const c = await evl(`(function () {
      var t = document.getElementById('node-' + FIRST_TILE).getBoundingClientRect();
      var v = vp.el.getBoundingClientRect();
      return { dx: (t.left + t.width / 2) - (v.left + v.width / 2),
               dy: (t.top + t.height / 2) - (v.top + v.height / 2) };
    })()`);
    ok(Math.abs(c.dx) <= 2 && Math.abs(c.dy) <= 2, '1:1: first tile centered',
      `dx=${c.dx.toFixed(1)} dy=${c.dy.toFixed(1)}`);
  }
  // focus regression: Show on tree centers kardashev-2 (era-5), both axes
  await realClick('[data-showtree="kardashev-2"]');
  await sleep(900);
  {
    const st = await camState();
    ok(st.lit.length === 1 && st.lit[0] === 'era-5', 'focus: era-5 lit');
    const c = await evl(`(function () {
      var t = document.getElementById('node-kardashev-2').getBoundingClientRect();
      var v = vp.el.getBoundingClientRect();
      return { dx: (t.left + t.width / 2) - (v.left + v.width / 2),
               dy: (t.top + t.height / 2) - (v.top + v.height / 2) };
    })()`);
    ok(Math.abs(c.dx) <= 2 && Math.abs(c.dy) <= 2, 'focus: tile centered on both axes',
      `dx=${c.dx.toFixed(1)} dy=${c.dy.toFixed(1)}`);
  }
  // traversal: the critical path fire -> ... -> 1977 fork -> branch
  // -> Era I -> endpoint, checked against the page's own DATA, then
  // walked with selectNode (the drawer's own jump machinery).
  {
    const CHAIN = ['controlled-fire', 'language', 'symbolic-representation',
      'agriculture', 'cities', 'writing', 'paper', 'printing',
      'scientific-method', 'industrialization', 'electricity',
      'vacuum-tube', 'transistor', 'integrated-circuit',
      'semiconductor-memory', 'ssd-breakthrough-1977',
      'replication-doctrine', 'eleven-core-socket',
      'twentyone-core-pentium-class', 'fifty-core-workstation',
      'hundred-core-server', 'two-hundred-core',
      'four-hundred-core-personal', 'five-hundred-core-continuum',
      'phext-substrate', 'personal-agi', 'ranch-compute'];
    const chainOk = await evl(`(function () {
      var bad = [];
      var CH = ${JSON.stringify(['controlled-fire', 'language', 'symbolic-representation',
        'agriculture', 'cities', 'writing', 'paper', 'printing',
        'scientific-method', 'industrialization', 'electricity',
        'vacuum-tube', 'transistor', 'integrated-circuit',
        'semiconductor-memory', 'ssd-breakthrough-1977',
        'replication-doctrine', 'eleven-core-socket',
        'twentyone-core-pentium-class', 'fifty-core-workstation',
        'hundred-core-server', 'two-hundred-core',
        'four-hundred-core-personal', 'five-hundred-core-continuum',
        'phext-substrate', 'personal-agi', 'ranch-compute'])};
      for (var i = 1; i < CH.length; i++) {
        var d = DATA[CH[i]];
        if (!d || d.prereqs.indexOf(CH[i - 1]) === -1) bad.push(CH[i]);
      }
      return bad;
    })()`);
    ok(chainOk.length === 0, 'traversal: DATA carries the full trunk->branch->Era I chain',
       chainOk.length ? 'broken at ' + chainOk.join(',') : CHAIN.length + ' links');
    for (const nid of ['controlled-fire', 'ssd-breakthrough-1977',
                       'five-hundred-core-continuum', 'phext-substrate']) {
      await evl(`selectNode('${nid}', true)`);
      await sleep(700);
      const c = await evl(`(function () {
        var t = document.getElementById('node-${nid}').getBoundingClientRect();
        var v = vp.el.getBoundingClientRect();
        var dr = document.getElementById('drawer');
        return { dx: (t.left + t.width / 2) - (v.left + v.width / 2),
                 dy: (t.top + t.height / 2) - (v.top + v.height / 2),
                 drawer: !dr.hidden && dr.textContent.indexOf(DATA['${nid}'].name) !== -1 };
      })()`);
      ok(Math.abs(c.dx) <= 2 && Math.abs(c.dy) <= 2 && c.drawer,
        'traversal: selectNode centers ' + nid + ' and opens its record',
        `dx=${c.dx.toFixed(1)} dy=${c.dy.toFixed(1)} drawer=${c.drawer}`);
    }
  }
  const exc = events.filter(e => e.method === 'Runtime.exceptionThrown');
  ok(exc.length === 0, 'no page exceptions', exc.length + ' thrown');
  console.log(fails ? `\n${fails} FAILURES` : '\nALL PASS');
  ws.close();
  process.exit(fails ? 1 : 0);
}
main().catch(e => { console.error('ACCEPTANCE FAILED TO RUN', e); process.exit(2); });
