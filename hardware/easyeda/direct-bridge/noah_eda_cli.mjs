// Usage: node noah_eda_cli.mjs status | last | apply-rules | drc | snapshot | apis | call <module> <method> [jsonParamsArray] | setup-b1 | apply-placement | restore-backup
const BASE = 'http://127.0.0.1:27189';
const [, , cmd, a, b, c] = process.argv;
async function rpc(cmd, args) {
  const r = await fetch(BASE + '/rpc', { method: 'POST', body: JSON.stringify({ cmd, args }) });
  return r.json();
}
let out;
switch (cmd) {
  case 'status': out = await (await fetch(BASE + '/status')).json(); break;
  case 'last': out = await (await fetch(BASE + '/last-result')).json(); break;
  case 'apply-rules': out = await rpc('apply_rules'); break;
  case 'drc': out = await rpc('drc_check'); break;
  case 'apply-placement': out = await (await fetch(BASE + '/apply-placement', { method: 'POST' })).json(); break;
  case 'restore-backup': out = await (await fetch(BASE + '/restore-backup', { method: 'POST' })).json(); break;
  case 'setup-b1': out = await (await fetch(BASE + '/setup-b1', { method: 'POST' })).json(); break;
  case 'snapshot': out = await rpc('get_rules_raw'); break;
  case 'apis': out = await rpc('list_eda_apis'); break;
  case 'call': out = await rpc('call_api', { module: a, method: b, params: c ? JSON.parse(c) : [] }); break;
  default: console.log('commands: status last apply-rules drc snapshot apis call setup-b1 apply-placement restore-backup'); process.exit(1);
}
console.log(JSON.stringify(out, null, 2));
