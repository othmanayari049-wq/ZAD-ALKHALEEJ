// node src/ports/run_detection.mjs [file.json] [z]  -> lists the disruptions found by the calibrated rule
import fs from 'node:fs';import vm from 'node:vm';
globalThis.window=globalThis;vm.runInThisContext(fs.readFileSync(new URL('./calib.js',import.meta.url),'utf8'));
const W=JSON.parse(fs.readFileSync(process.argv[2]||'data/weekly_all_ports.json','utf8')),z=+(process.argv[3]||4);
const E=globalThis.PT4.real(globalThis.PT4.setup(W),z);console.log('ports',Object.keys(W).length,'z',z,'disruptions',E.length);
for(const e of E)console.log([e.c,new Date(Date.UTC(2019,0,1)+e.s*6048e5).toISOString().slice(0,10),e.d+(e.x?'+':'')].join(' '));
