// Node runner: loads the real browser engine + sample and writes every scenario as JSON.
// Usage: node materials/mcl-node.js out.json [faultScale]
global.window = {};
const path = require("path"), fs = require("fs");
const D = require(path.join(__dirname, "..", "assets", "mcl-sample.js"));
const M = require(path.join(__dirname, "..", "assets", "mcl-live.js"));
const E = M.makeEngine(D);
const strip = r => { const o = {}; Object.keys(r).forEach(k => { if (k[0] !== "_") o[k] = r[k]; }); return o; };
const ch = M.CANON_CHANGE, ij = E.find(ch.node, ch.col);
const canon = {}, all = {};
M.LADDER.concat(M.TRAPS).forEach(r => { canon[r.id] = strip(E.compute(ij[0], ij[1], ch.type, r.s)); });
D.nodes.forEach((n, i) => {
  const cols = [-1, 0].concat(n.c.length > 1 ? [n.c.length - 1] : []);
  cols.forEach(j => M.TYPES.forEach(ty => M.LADDER.concat(M.TRAPS).forEach(r => {
    all[i + "|" + j + "|" + ty + "|" + r.id] = strip(E.compute(i, j, ty, r.s));
  })));
});
if (process.argv[3]) { const k = Object.keys(all)[57]; all[k].trueN = all[k].trueN + 1; } // planted fault
fs.writeFileSync(process.argv[2], JSON.stringify({ canon, all }));
console.log("node scenarios", Object.keys(all).length);
