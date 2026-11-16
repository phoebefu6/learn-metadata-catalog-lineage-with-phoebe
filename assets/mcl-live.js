/* mcl-live.js - the lineage blast-radius bench (learn-metadata-catalog-lineage-with-phoebe).
   Engine: a real graph walk over the Constructed Ferngrove graph in mcl-sample.js.
   TRUE impact = column-level walk over every edge, including edges no tool captured.
   REPORTED impact = walk over only the edges the chosen capture methods see; column level only
   where that capture carries column detail, table level otherwise.
   materials/mcl_reference.py computes the same numbers; materials/compare-ladder.py checks them.
   No dependencies. Works in the browser and in node (module.exports). */
(function (root) {
  "use strict";

  var TYPES = ["rename", "drop", "type", "semantic", "freshness"];
  var TYPE_LABEL = {
    rename: "Rename the column", drop: "Drop the column", type: "Change its type",
    semantic: "Change what it means", freshness: "Delay the whole table"
  };
  var TYPE_READ = {
    rename: "Every query that names the column fails loudly on the next run.",
    drop: "Every query that reads the column fails loudly on the next run.",
    type: "Some queries fail, some silently cast; both reach the same assets.",
    semantic: "Nothing fails. Every number downstream changes meaning in silence.",
    freshness: "A late table delays every job that reads it, whole table by whole table. Both walks run at table level."
  };
  var LADDER = [
    { id: "r0", label: "As found", s: { cov: 0, col: 0, own: 0, cert: 0 } },
    { id: "r1", label: "Owners assigned", s: { cov: 0, col: 0, own: 1, cert: 0 } },
    { id: "r2", label: "Parsed lineage", s: { cov: 1, col: 0, own: 1, cert: 0 } },
    { id: "r3", label: "+ emitted lineage", s: { cov: 2, col: 0, own: 1, cert: 0 } },
    { id: "r4", label: "+ column level", s: { cov: 2, col: 1, own: 1, cert: 0 } },
    { id: "r5", label: "Certified paths", s: { cov: 3, col: 1, own: 1, cert: 1 } }
  ];
  var TRAPS = [
    { id: "t1", label: "Trust parsed lineage only", s: { cov: 1, col: 1, own: 1, cert: 1 } },
    { id: "t2", label: "Trust table level only", s: { cov: 3, col: 0, own: 1, cert: 1 } }
  ];
  var CANON_CHANGE = { node: "raw.pos_line_items", col: "net_amount", type: "rename" };

  function pct(a, b) { return b === 0 ? null : Math.floor((200 * a + b) / (2 * b)); }

  function makeEngine(D) {
    var OUT = D.nodes.map(function () { return []; });
    D.edges.forEach(function (e, i) { OUT[e.f].push(i); });

    function propagate(startNode, startCols, edgeOk, useCol) {
      var hit = {}; hit[startNode] = {};
      var work = [];
      startCols.forEach(function (c) { hit[startNode][c] = true; work.push([startNode, c]); });
      var fallback = {}, full = {};
      while (work.length) {
        var w = work.pop(), n = w[0], c = w[1];
        var outs = OUT[n];
        for (var k = 0; k < outs.length; k++) {
          var ei = outs[k], e = D.edges[ei];
          if (!edgeOk(e)) continue;
          var t = e.t;
          if (useCol && e.k) {
            for (var q = 0; q < e.p.length; q++) {
              if (e.p[q][0] === c) {
                var tc = e.p[q][1];
                if (!hit[t]) hit[t] = {};
                if (!hit[t][tc]) { hit[t][tc] = true; work.push([t, tc]); }
              }
            }
          } else {
            if (useCol) fallback[ei] = true;
            if (full[t]) continue;
            full[t] = true;
            if (!hit[t]) hit[t] = {};
            for (var j = 0; j < D.nodes[t].c.length; j++) {
              if (!hit[t][j]) { hit[t][j] = true; work.push([t, j]); }
            }
          }
        }
      }
      var nodes = [];
      Object.keys(hit).forEach(function (key) {
        var id = +key;
        if (id !== startNode && Object.keys(hit[id]).length) nodes.push(id);
      });
      nodes.sort(function (a, b) { return a - b; });
      return { nodes: nodes, fallback: Object.keys(fallback).length };
    }

    function uniq(arr) {
      var seen = {}, out = [];
      arr.forEach(function (x) { if (!seen[x]) { seen[x] = true; out.push(x); } });
      return out.sort(function (a, b) { return a - b; });
    }

    function compute(nodeI, colI, ctype, s) {
      var start = [];
      if (ctype === "freshness" || colI < 0) {
        for (var j = 0; j < D.nodes[nodeI].c.length; j++) start.push(j);
      } else start = [colI];
      /* a delay is a whole-table event: both walks run at table level for freshness */
      var grain = ctype !== "freshness";
      var truth = propagate(nodeI, start, function () { return true; }, grain).nodes;
      var rp = s.cov === 0 ? { nodes: [], fallback: 0 }
        : propagate(nodeI, start, function (e) { return e.m < s.cov; }, !!s.col && grain);
      var T = {}, R = {};
      truth.forEach(function (n) { T[n] = true; });
      rp.nodes.forEach(function (n) { R[n] = true; });
      var both = truth.filter(function (n) { return R[n]; });
      var missed = truth.filter(function (n) { return !R[n]; });
      var falseA = rp.nodes.filter(function (n) { return !T[n]; });
      var own = function (n) { return s.own ? D.nodes[n].oa : D.nodes[n].of; };
      var cert = function (n) { return s.cert ? D.nodes[n].ca : D.nodes[n].cf; };
      var dash = function (ns) { return ns.filter(function (n) { return D.nodes[n].k === "dashboard"; }); };
      var cons = function (ns) { var a = []; ns.forEach(function (n) { a = a.concat(D.nodes[n].u); }); return uniq(a); };
      var owners = function (ns) { return uniq(ns.map(own).filter(function (o) { return o >= 0; })); };
      var unowned = truth.filter(function (n) { return own(n) < 0; });
      var uncert = truth.filter(function (n) { return !cert(n); });
      return {
        trueN: truth.length, repN: rp.nodes.length, missed: missed.length, falseAlarms: falseA.length,
        trueDash: dash(truth).length, repDashHit: dash(both).length, falseDash: dash(falseA).length,
        trueCons: cons(truth).length, warnedCons: cons(both).length,
        ownersNeeded: owners(truth).length, ownersNotified: owners(rp.nodes).length, ownersRight: owners(both).length,
        unownedTrue: unowned.length, uncertTrue: uncert.length, fallback: rp.fallback,
        pctSeen: pct(both.length, truth.length), pctUnowned: pct(unowned.length, truth.length),
        pctUncert: pct(uncert.length, truth.length),
        missedIds: missed, falseIds: falseA,
        _truth: truth, _rep: rp.nodes, _both: both, _own: own, _cert: cert
      };
    }

    function find(nid, col) {
      var i = -1;
      for (var k = 0; k < D.nodes.length; k++) if (D.nodes[k].id === nid) { i = k; break; }
      var j = col ? D.nodes[i].c.indexOf(col) : -1;
      return [i, j];
    }

    /* why was a true-hit asset missed? the capture method of its cheapest inbound true edge */
    function whyMissed(n, s, truthSet) {
      var best = 9;
      D.edges.forEach(function (e) {
        if (e.t === n && (truthSet[e.f] || e.f === truthSet._start)) best = Math.min(best, e.m);
      });
      if (best === 9) return "unknown";
      if (best < s.cov) return "upstream gap";
      return D.methods[best];
    }

    return { compute: compute, find: find, whyMissed: whyMissed, data: D };
  }

  var api = { makeEngine: makeEngine, LADDER: LADDER, TRAPS: TRAPS, TYPES: TYPES, CANON_CHANGE: CANON_CHANGE, pct: pct };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }

  /* ------------------------------------------------------------------ widget */
  var D = root.MCL_DATA;
  if (!D) return;
  var ENG = makeEngine(D);
  var KIND_ORDER = ["raw", "staging", "intermediate", "mart", "metric", "ml", "export", "notebook", "dashboard"];
  var KIND_LABEL = {
    raw: "Raw tables", staging: "Staging", intermediate: "Intermediate", mart: "Marts", metric: "Metrics",
    ml: "ML features and models", export: "Exports", notebook: "Notebooks", dashboard: "Dashboards"
  };
  var COV_LABEL = ["No lineage captured", "Parsed SQL only", "Parsed + emitted (OpenLineage)", "Parsed + emitted + manual"];

  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function short(id) { var p = id.indexOf("."); return p < 0 ? id : id.slice(p + 1); }
  function fmtPct(v) { return v === null ? "-" : v + "%"; }

  function build(host, idx) {
    var startRung = host.getAttribute("data-rung");
    if (startRung === null) startRung = "r0";
    var nodeAttr = host.getAttribute("data-node");
    var colAttr = host.getAttribute("data-col");
    var typeAttr = host.getAttribute("data-type");
    var st = {
      node: nodeAttr === null ? CANON_CHANGE.node : nodeAttr,
      col: colAttr === null ? CANON_CHANGE.col : colAttr,
      type: typeAttr === null ? CANON_CHANGE.type : typeAttr,
      s: { cov: 0, col: 0, own: 0, cert: 0 }, rung: startRung
    };
    var all = LADDER.concat(TRAPS);
    all.forEach(function (r) { if (r.id === startRung) st.s = JSON.parse(JSON.stringify(r.s)); });
    var P = "mcl" + idx + "-";

    var opts = KIND_ORDER.map(function (k) {
      var items = D.nodes.map(function (n, i) { return [n, i]; }).filter(function (x) { return x[0].k === k; });
      return '<optgroup label="' + esc(KIND_LABEL[k]) + '">' + items.map(function (x) {
        return '<option value="' + esc(x[0].id) + '">' + esc(short(x[0].id)) + "</option>";
      }).join("") + "</optgroup>";
    }).join("");

    host.innerHTML =
      '<div class="mcl-head"><h4>Ferngrove blast-radius bench</h4>' +
      '<p class="mcl-rail"><b>Constructed Ferngrove example.</b> ' + D.nodes.length + " assets, " + D.edges.length +
      " edges, every owner and date constructed. The graph walk is computed for real in your browser. " +
      "True impact walks every edge at column level; which edges each capture method sees is a <b>simulated</b> assignment, labelled, never measured.</p></div>" +
      '<div class="mcl-pick">' +
      '<label>Asset<select id="' + P + 'node">' + opts + "</select></label>" +
      '<label>Column<select id="' + P + 'col"></select></label>' +
      '<label>Change<select id="' + P + 'type">' + TYPES.map(function (t) {
        return '<option value="' + t + '">' + TYPE_LABEL[t] + "</option>"; }).join("") + "</select></label></div>" +
      '<p class="mcl-typeread" id="' + P + 'tread"></p>' +
      '<div class="mcl-rungs" role="group" aria-label="Ladder presets">' + LADDER.map(function (r) {
        return '<button type="button" class="mcl-rung" data-r="' + r.id + '"><b>' + r.id.toUpperCase() + "</b> " + esc(r.label) + "</button>";
      }).join("") + "</div>" +
      '<div class="mcl-rungs mcl-traps" role="group" aria-label="Trap presets">' + TRAPS.map(function (r) {
        return '<button type="button" class="mcl-rung is-trap" data-r="' + r.id + '"><b>Trap</b> ' + esc(r.label) + "</button>";
      }).join("") + "</div>" +
      '<div class="mcl-levers">' +
      '<label>Lineage coverage<select id="' + P + 'cov">' + COV_LABEL.map(function (l, i) {
        return '<option value="' + i + '">' + l + "</option>"; }).join("") + "</select></label>" +
      '<label class="mcl-check"><input type="checkbox" id="' + P + 'colon"> Column level where captured</label>' +
      '<label>Owners<select id="' + P + 'own"><option value="0">As found</option><option value="1">After the ownership drive</option></select></label>' +
      '<label>Certification<select id="' + P + 'cert"><option value="0">As found</option><option value="1">After the certification drive</option></select></label>' +
      "</div>" +
      '<div class="mcl-headline" id="' + P + 'head" aria-live="polite"></div>' +
      '<div class="mcl-metrics" id="' + P + 'metrics"></div>' +
      '<div class="mcl-legend"><span class="mcl-chip is-src">changed</span><span class="mcl-chip is-hit">hit, and the catalog shows it</span>' +
      '<span class="mcl-chip is-miss">hit, catalog cannot see it</span><span class="mcl-chip is-false">catalog says hit, it is not</span></div>' +
      '<div class="mcl-lanes" id="' + P + 'lanes"></div>' +
      '<details class="mcl-notify"><summary>Who to tell, and what the catalog misses</summary><div id="' + P + 'notify"></div></details>';

    var $ = function (id) { return host.querySelector("#" + P + id); };
    var nodeSel = $("node"), colSel = $("col"), typeSel = $("type");

    function fillCols() {
      var ij = ENG.find(st.node, null);
      var n = D.nodes[ij[0]];
      colSel.innerHTML = '<option value="">(whole table)</option>' + n.c.map(function (c) {
        return '<option value="' + esc(c) + '">' + esc(c) + "</option>"; }).join("");
      if (st.col && n.c.indexOf(st.col) < 0) st.col = "";
      colSel.value = st.col || "";
    }

    function syncControls() {
      nodeSel.value = st.node; fillCols(); typeSel.value = st.type;
      $("cov").value = String(st.s.cov); $("colon").checked = !!st.s.col;
      $("own").value = String(st.s.own); $("cert").value = String(st.s.cert);
      host.querySelectorAll(".mcl-rung").forEach(function (b) { b.classList.toggle("is-on", b.getAttribute("data-r") === st.rung); });
    }

    function render() {
      var ij = ENG.find(st.node, st.col || null);
      var r = ENG.compute(ij[0], ij[1], st.type, st.s);
      host._last = r;
      $("tread").textContent = TYPE_READ[st.type] + (st.type === "freshness" ? " Column choice and the column-level lever do not apply." : "");
      var verdictCls = r.trueN === 0 ? "is-ok" : (r.missed === 0 && r.falseAlarms === 0 ? "is-good" : (r.pctSeen !== null && r.pctSeen < 50 ? "is-bad" : "is-ok"));
      $("head").className = "mcl-headline " + verdictCls;
      $("head").innerHTML = '<span class="mcl-big"><b data-k="repN">' + r.repN + '</b> assets the catalog reports</span>' +
        '<span class="mcl-vs">vs</span><span class="mcl-big"><b data-k="trueN">' + r.trueN + "</b> assets truly hit</span>";
      var tiles = [
        ["pctSeen", "Share of the true blast radius the catalog shows", fmtPct(r.pctSeen), "measured"],
        ["missed", "Hit but invisible: impact the graph cannot see", r.missed, "measured"],
        ["falseAlarms", "False alarms: reported, not truly hit", r.falseAlarms, "measured"],
        ["repDashHit", "Dashboards hit that the catalog shows", r.repDashHit + " of " + r.trueDash, "measured"],
        ["warnedCons", "Consumer groups you can warn", r.warnedCons + " of " + r.trueCons, "measured"],
        ["ownersNotified", "Owners the report would notify", r.ownersNotified + " (" + r.ownersNeeded + " needed)", "measured"],
        ["pctUnowned", "True blast radius with no owner", fmtPct(r.pctUnowned), "measured"],
        ["pctUncert", "True blast radius uncertified", fmtPct(r.pctUncert), "measured"],
        ["fallback", "Edges walked at table level (no column detail)", st.s.col ? r.fallback : "column level off", "measured"]
      ];
      $("metrics").innerHTML = tiles.map(function (t) {
        return '<div class="mcl-metric"><span class="mcl-mlabel">' + esc(t[1]) + '</span><span class="mcl-mvalue" data-k="' + t[0] + '">' + esc(t[2]) + "</span></div>";
      }).join("");

      var status = {};
      r._truth.forEach(function (n) { status[n] = "is-miss"; });
      r._both.forEach(function (n) { status[n] = "is-hit"; });
      r.falseIds.forEach(function (n) { status[n] = "is-false"; });
      status[ij[0]] = "is-src";
      $("lanes").innerHTML = KIND_ORDER.map(function (k) {
        var ns = D.nodes.map(function (n, i) { return i; }).filter(function (i) { return D.nodes[i].k === k && status[i]; });
        if (!ns.length) return "";
        return '<div class="mcl-lane"><span class="mcl-lname">' + esc(KIND_LABEL[k]) + " <i>" + ns.length + "</i></span><div class=\"mcl-chips\">" +
          ns.map(function (i) { return '<span class="mcl-chip ' + status[i] + '" title="' + esc(D.nodes[i].l) + '">' + esc(short(D.nodes[i].id)) + "</span>"; }).join("") + "</div></div>";
      }).join("") || '<p class="mcl-empty">Nothing downstream reads this. Try another column or "Delay the whole table".</p>';

      var tset = {}; r._truth.forEach(function (n) { tset[n] = true; }); tset._start = ij[0];
      var byOwner = {};
      r._truth.forEach(function (n) {
        var o = r._own(n), key = o >= 0 ? D.owners[o] : "No owner";
        (byOwner[key] = byOwner[key] || []).push(n);
      });
      var rows = Object.keys(byOwner).sort().map(function (o) {
        return "<tr><th>" + esc(o) + "</th><td>" + byOwner[o].map(function (n) {
          var tag = status[n] === "is-hit" ? "" : ' <em class="mcl-why">missed: ' + esc(ENG.whyMissed(n, st.s, tset)) + "</em>";
          return esc(short(D.nodes[n].id)) + ' <span class="mcl-days">' + D.nodes[n].d + "d</span>" + tag;
        }).join(", ") + "</td></tr>";
      }).join("");
      $("notify").innerHTML = '<p class="mcl-hint">Every truly hit asset, grouped by owner under the current owner setting. "Nd" is days since someone last verified it. A missed asset names the capture method its inbound edge needs: <b>manual</b> means only a hand-entered edge would show it, <b>dark</b> means no tool and no person ever recorded it.</p>' +
        '<div class="mcl-tablewrap"><table class="mcl-table"><thead><tr><th>Owner</th><th>Truly hit assets</th></tr></thead><tbody>' + rows + "</tbody></table></div>";
    }

    nodeSel.addEventListener("change", function () { st.node = nodeSel.value; st.col = ""; fillCols(); render(); });
    colSel.addEventListener("change", function () { st.col = colSel.value; render(); });
    typeSel.addEventListener("change", function () { st.type = typeSel.value; render(); });
    function lever() {
      st.s = { cov: +$("cov").value, col: $("colon").checked ? 1 : 0, own: +$("own").value, cert: +$("cert").value };
      st.rung = ""; all.forEach(function (r) { if (JSON.stringify(r.s) === JSON.stringify(st.s)) st.rung = r.id; });
      syncControls(); render();
    }
    ["cov", "colon", "own", "cert"].forEach(function (id) { $(id).addEventListener("change", lever); });
    host.querySelectorAll(".mcl-rung").forEach(function (b) {
      b.addEventListener("click", function () { setRung(b.getAttribute("data-r")); });
    });
    function setRung(id) {
      all.forEach(function (r) { if (r.id === id) { st.s = JSON.parse(JSON.stringify(r.s)); st.rung = id; } });
      syncControls(); render(); return host._last;
    }
    function setChange(node, col, type) {
      st.node = node; st.col = col || ""; if (type) st.type = type; syncControls(); render(); return host._last;
    }
    syncControls(); render();
    return { setRung: setRung, setChange: setChange, state: st, last: function () { return host._last; } };
  }

  function init() {
    var hosts = document.querySelectorAll(".mcl-bench");
    root.MCL_BENCH = { engine: ENG, instances: [] };
    hosts.forEach(function (h, i) { root.MCL_BENCH.instances.push(build(h, i)); });
    if (root.MCL_BENCH.instances.length) {
      root.MCL_BENCH.setRung = root.MCL_BENCH.instances[0].setRung;
      root.MCL_BENCH.setChange = root.MCL_BENCH.instances[0].setChange;
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})(typeof window !== "undefined" ? window : this);
