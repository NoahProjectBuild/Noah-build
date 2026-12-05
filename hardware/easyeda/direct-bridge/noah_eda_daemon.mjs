// Noah EasyEDA direct-bridge daemon. Zero dependencies. Listens on 127.0.0.1:27189 only.
// Flags: --auto-rules, --setup-b1, --apply-placement (default: passive bridge only).
// HTTP: GET /status, GET /last-result, POST /rpc {cmd,args}   WebSocket: EasyEDA extension (noah-direct-control)
import http from 'node:http';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HOST = '127.0.0.1', PORT = 27189;
const DIR = path.dirname(fileURLToPath(import.meta.url));
const LAST = path.join(DIR, 'last_rule_execution.json');
let sock = null, autoApplyRulesPending = process.argv.includes('--auto-rules') && !process.argv.includes('--no-auto');
let nextId = 1;
let setupB1Pending = process.argv.includes('--setup-b1');
const LASTB1 = path.join(DIR, 'last_b1_setup.json');
let placementPending = process.argv.includes('--apply-placement');
const PAYLOAD = path.join(DIR, 'optimal_placement_payload.json');
const BACKUP = path.join(DIR, 'backup_before_optimal_placement.json');
const LASTPLACE = path.join(DIR, 'last_placement_execution.json');
const pending = new Map();
let lastEvent = null;

function frame(str) {
  const p = Buffer.from(str);
  let h;
  if (p.length < 126) h = Buffer.from([0x81, p.length]);
  else if (p.length < 65536) { h = Buffer.alloc(4); h[0] = 0x81; h[1] = 126; h.writeUInt16BE(p.length, 2); }
  else { h = Buffer.alloc(10); h[0] = 0x81; h[1] = 127; h.writeBigUInt64BE(BigInt(p.length), 2); }
  return Buffer.concat([h, p]);
}
function rpc(cmd, args = {}, timeout = 120000) {
  return new Promise((res, rej) => {
    if (!sock) return rej(new Error('EasyEDA extension not connected'));
    const id = nextId++;
    const t = setTimeout(() => { pending.delete(id); rej(new Error('timeout')); }, timeout);
    pending.set(id, { res, rej, t });
    sock.write(frame(JSON.stringify({ id, cmd, args })));
  });
}
const MIL = 0.0254;
async function applyItems(items, label) {
  const results = [];
  for (const it of items) {
    try {
      const r = await rpc('call_api', { module: 'pcb_PrimitiveComponent', method: 'modify', params: [it.primitiveId, { x: it.x, y: it.y, rotation: it.rotation }] }, 30000);
      results.push({ d: it.designator, ok: !!r, rx: r && r.x, ry: r && r.y });
    } catch (e) { results.push({ d: it.designator, err: e.message }); }
  }
  let drc = null;
  try { const d = await rpc('call_api', { module: 'pcb_Drc', method: 'checkDetailed', params: [false] }, 120000);
    const by = {}; for (const v of d.violations || []) { const k = v.ruleName + '|' + v.errorType; by[k] = (by[k] || 0) + 1; }
    drc = { total: d.totalCount, by }; } catch (e) { drc = { err: e.message }; }
  try { await rpc('call_api', { module: 'pcb_Drc', method: 'check', params: [false, true, true] }, 120000); } catch {}
  const out = { label, moved: results.filter(r => r.ok).length, failed: results.filter(r => !r.ok), drc, at: new Date().toISOString() };
  fs.writeFileSync(LASTPLACE, JSON.stringify(out, null, 2));
  return out;
}
async function applyPlacement() {
  const items = JSON.parse(fs.readFileSync(PAYLOAD, 'utf8')).filter(i => !i.fixed);
  return applyItems(items, 'apply-placement');
}
async function restoreBackup() {
  const items = JSON.parse(fs.readFileSync(BACKUP, 'utf8')).map(c => ({ primitiveId: c.primitiveId, designator: c.designator, x: c.x, y: c.y, rotation: c.rotation }));
  return applyItems(items, 'restore-backup');
}
setInterval(() => { if (sock) try { sock.write(frame(JSON.stringify({ type: 'ping_hb', ts: Date.now() }))); } catch {} }, 10000);

function onMessage(text) {
  let m; try { m = JSON.parse(text); } catch { return; }
  if (m.type === 'hello') {
    console.log('extension connected', m);
    if (setupB1Pending && m.version && m.version >= '1.0.4') {
      setupB1Pending = false;
      setTimeout(() => rpc('setup_b1_planes', {}, 180000).then(r => { fs.writeFileSync(LASTB1, JSON.stringify(r, null, 2)); console.log('setup-b1 done', JSON.stringify(r).slice(0, 300)); }).catch(e => console.log('setup-b1 failed', e.message)), 1200);
    }
    if (placementPending) {
      placementPending = false;
      setTimeout(() => applyPlacement().then(r => console.log('auto placement done', r.moved, JSON.stringify(r.drc))).catch(e => console.log('placement failed', e.message)), 1500);
    }
    if (autoApplyRulesPending) {
      autoApplyRulesPending = false;
      rpc('apply_rules').then(r => { fs.writeFileSync(LAST, JSON.stringify(r, null, 2)); console.log('auto apply_rules done'); })
        .catch(e => console.log('auto apply failed', e.message));
    }
  } else if (m.type === 'response') {
    const p = pending.get(m.id); if (!p) return;
    clearTimeout(p.t); pending.delete(m.id);
    m.ok ? p.res(m.result) : p.rej(new Error(m.error));
  } else if (m.type === 'event') {
    lastEvent = m;
    if (m.event === 'apply_rules_result') fs.writeFileSync(LAST, JSON.stringify(m.result, null, 2));
    if (m.event === 'snapshot') fs.writeFileSync(path.join(DIR, 'last_drc_snapshot.json'), JSON.stringify(m.result, null, 2));
  }
}

const server = http.createServer(async (req, res) => {
  const out = (code, o) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(JSON.stringify(o)); };
  if (req.method === 'GET' && req.url === '/status')
    return out(200, { daemon: 'running', extensionConnected: !!sock, autoApplyRulesPending, placementPending, setupB1Pending });
  if (req.method === 'GET' && req.url === '/last-result')
    return out(200, fs.existsSync(LAST) ? JSON.parse(fs.readFileSync(LAST, 'utf8')) : { none: true });
  if (req.method === 'POST' && req.url === '/setup-b1') { try { const r = await rpc('setup_b1_planes', {}, 180000); fs.writeFileSync(LASTB1, JSON.stringify(r, null, 2)); return out(200, { ok: true, result: r }); } catch (e) { return out(500, { ok: false, error: e.message }); } }
  if (req.method === 'POST' && req.url === '/apply-placement') { try { return out(200, { ok: true, result: await applyPlacement() }); } catch (e) { return out(500, { ok: false, error: e.message }); } }
  if (req.method === 'POST' && req.url === '/restore-backup') { try { return out(200, { ok: true, result: await restoreBackup() }); } catch (e) { return out(500, { ok: false, error: e.message }); } }
  if (req.method === 'POST' && req.url === '/rpc') {
    let b = ''; for await (const c of req) b += c;
    try { const { cmd, args } = JSON.parse(b || '{}'); return out(200, { ok: true, result: await rpc(cmd, args) }); }
    catch (e) { return out(500, { ok: false, error: e.message }); }
  }
  out(404, { error: 'not found' });
});

server.on('upgrade', (req, socket) => {
  const key = req.headers['sec-websocket-key'];
  if (!key) return socket.destroy();
  const acc = crypto.createHash('sha1').update(key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  socket.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + acc + '\r\n\r\n');
  if (sock) try { sock.destroy(); } catch {}
  sock = socket;
  let buf = Buffer.alloc(0), frags = [];
  socket.on('data', d => {
    buf = Buffer.concat([buf, d]);
    for (;;) {
      if (buf.length < 2) return;
      const fin = !!(buf[0] & 0x80), op = buf[0] & 0x0f, masked = !!(buf[1] & 0x80);
      let len = buf[1] & 0x7f, off = 2;
      if (len === 126) { if (buf.length < 4) return; len = buf.readUInt16BE(2); off = 4; }
      else if (len === 127) { if (buf.length < 10) return; len = Number(buf.readBigUInt64BE(2)); off = 10; }
      const mlen = masked ? 4 : 0;
      if (buf.length < off + mlen + len) return;
      let payload = buf.subarray(off + mlen, off + mlen + len);
      if (masked) { const mk = buf.subarray(off, off + 4); payload = Buffer.from(payload.map((v, i) => v ^ mk[i % 4])); }
      buf = buf.subarray(off + mlen + len);
      if (op === 8) { socket.end(); return; }
      if (op === 9) { socket.write(Buffer.concat([Buffer.from([0x8a, payload.length]), payload])); continue; }
      if (op === 1 || op === 0) {
        frags.push(payload);
        if (fin) { const t = Buffer.concat(frags).toString('utf8'); frags = []; onMessage(t); }
      }
    }
  });
  const gone = () => { if (sock === socket) { sock = null; console.log('extension disconnected'); } };
  socket.on('close', gone); socket.on('error', gone);
});

server.listen(PORT, HOST, () => console.log(`noah daemon on ${HOST}:${PORT} autoApply=${autoApplyRulesPending}`));
