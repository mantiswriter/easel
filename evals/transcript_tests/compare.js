// Scores a Claude reply against the expected fields for one test case.
// Used by compare.html (inlined by build.py) and from the command line:
//   node compare.js expected/expected.json replies/        (one file per case, named <CASE_ID>.txt or .json)
//   node compare.js expected/expected.json NEW-03 reply.txt
(function (root) {
  const NS = "not stated";
  const SPECIAL = ["not_sure", "declined"];

  function isNS(v) {
    if (v === null || v === undefined) return true;
    if (Array.isArray(v)) return false;
    const s = String(v).trim().toLowerCase().replace(/[_-]/g, " ");
    return s === "" || s === "not stated" || s === "n/a" || s === "na" || s === "not discussed" || s === "not mentioned";
  }

  function norm(kind, v) {
    if (isNS(v)) return NS;
    if (typeof v === "string" && SPECIAL.includes(v.trim().toLowerCase())) return v.trim().toLowerCase();
    if (kind === "many") {
      const arr = Array.isArray(v) ? v : String(v).split(/[;,]/);
      const s = arr.map(x => String(x).trim().toLowerCase()).filter(Boolean);
      return s.length ? s.sort() : NS;
    }
    if (kind === "ages") {
      if (typeof v === "string" && v.trim().toLowerCase() === "none") return "none";
      const arr = Array.isArray(v) ? v : String(v).split(/[;,]/);
      if (!arr.length) return "none";
      return arr.map(x => Math.round(Number(String(x).trim()))).sort((a, b) => a - b);
    }
    if (kind === "number") {
      if (typeof v === "number") return v;
      const n = Number(String(v).replace(/[$,\s]/g, ""));
      return isNaN(n) ? String(v).trim().toLowerCase() : n;
    }
    if (kind === "date") {
      const s = String(v).trim();
      if (/^\d{4}-\d{2}$/.test(s)) return s + "-15";
      return s.slice(0, 10);
    }
    if (kind === "text") return String(v).trim().toLowerCase().replace(/\s+county$/, "");
    if (v === true) return "yes";
    if (v === false) return "no";
    const s = String(v).trim().toLowerCase();
    return s === "true" ? "yes" : s === "false" ? "no" : s;
  }

  function days(a, b) {
    const da = Date.parse(a + "T00:00:00Z"), db = Date.parse(b + "T00:00:00Z");
    return isNaN(da) || isNaN(db) ? Infinity : Math.abs(da - db) / 86400000;
  }

  // Does answer `got` (normalized) equal one expected value `want` (normalized)?
  function same(kind, got, want, spec, exp) {
    if (got === NS || want === NS || typeof got === "string" && SPECIAL.includes(got) || typeof want === "string" && SPECIAL.includes(want))
      return JSON.stringify(got) === JSON.stringify(want);
    if (kind === "number") {
      if (typeof got !== "number" || typeof want !== "number") return got === want;
      const tol = exp.tolerance ?? spec.tolerance ?? 0;
      return Math.abs(got - want) <= Math.max(0.5, Math.abs(want) * tol);
    }
    if (kind === "date") return days(got, want) <= (exp.tolerance_days ?? spec.tolerance_days ?? 0);
    if (kind === "many") {
      if (!Array.isArray(got) || !Array.isArray(want)) return false;
      const opt = (exp.optional || []).map(x => String(x).toLowerCase());
      return want.every(x => got.includes(x)) && got.every(x => want.includes(x) || opt.includes(x));
    }
    return JSON.stringify(got) === JSON.stringify(want);
  }

  function parseReply(text) {
    let t = String(text).trim().replace(/^```(?:json)?/m, "").replace(/```\s*$/m, "");
    const a = t.indexOf("{"), b = t.lastIndexOf("}");
    if (a < 0 || b < a) throw new Error("No JSON object found in the reply.");
    const obj = JSON.parse(t.slice(a, b + 1));
    const fields = obj.fields && typeof obj.fields === "object" ? obj.fields : obj;
    return { case_id: obj.case_id || null, fields };
  }

  const squash = s => String(s).replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/\s+/g, " ").trim();

  function scoreCase(spec, kase, replyText) {
    const { case_id, fields } = parseReply(replyText);
    const transcript = squash(kase.transcript.join("\n"));
    const rows = [];
    for (const s of spec) {
      const exp = kase.expected[s.field];
      const raw = fields[s.field];
      const present = raw !== undefined;
      const gotRaw = raw && typeof raw === "object" && !Array.isArray(raw) ? raw.value : raw;
      const quote = raw && typeof raw === "object" && !Array.isArray(raw) ? raw.quote : undefined;
      const got = norm(s.kind, gotRaw);
      const wants = [exp.value, ...(exp.accept || [])].map(w => norm(s.kind, w));
      const want = wants[0];
      let status;
      if (wants.some(w => same(s.kind, got, w, s, exp))) status = "match";
      else if (got === NS) status = "missed";
      else if (want === NS) status = "made_up";
      else status = "wrong";
      let quoteCheck = "";
      if (got !== NS) {
        if (!quote || isNS(quote)) quoteCheck = "no quote";
        else quoteCheck = transcript.includes(squash(quote)) ? "verbatim" : "NOT in transcript";
      }
      rows.push({ field: s.field, label: s.label, expected: exp.value, accept: exp.accept || [], optional: exp.optional || [],
                  note: exp.note || "", got: present ? gotRaw : "(missing)", quote: quote || "", status, quoteCheck });
    }
    const count = k => rows.filter(r => r.status === k).length;
    const summary = { case_id: kase.id, reply_case_id: case_id, fields: rows.length, match: count("match"), wrong: count("wrong"),
                      missed: count("missed"), made_up: count("made_up"),
                      bad_quotes: rows.filter(r => r.quoteCheck === "NOT in transcript").length,
                      missing_fields: rows.filter(r => r.got === "(missing)").length };
    summary.accuracy = Math.round(1000 * summary.match / rows.length) / 10;
    return { summary, rows };
  }

  const api = { NS, scoreCase, parseReply, norm };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.Compare = api;

  if (typeof require !== "undefined" && require.main === module) {
    const fs = require("fs"), path = require("path");
    const [gold, target, file] = process.argv.slice(2);
    if (!gold || !target) { console.error("usage: node compare.js expected/expected.json <replies_dir | CASE_ID reply.txt>"); process.exit(2); }
    const data = JSON.parse(fs.readFileSync(gold, "utf8"));
    const byId = Object.fromEntries(data.cases.map(c => [c.id, c]));
    const jobs = file ? [[target, file]] : fs.readdirSync(target).filter(f => /\.(txt|json|md)$/.test(f))
      .map(f => [path.basename(f).replace(/\.(txt|json|md)$/, ""), path.join(target, f)]);
    const out = [["case", "accuracy_%", "match", "wrong", "missed", "made_up", "bad_quotes", "missing_fields"].join(",")];
    for (const [id, f] of jobs) {
      if (!byId[id]) { console.error(`skip ${f}: no case ${id}`); continue; }
      let r;
      try { r = scoreCase(data.fields, byId[id], fs.readFileSync(f, "utf8")); }
      catch (e) { console.error(`${id}: ${e.message}`); continue; }
      const s = r.summary;
      if (file || process.env.VERBOSE) for (const x of r.rows) if (x.status !== "match" || x.quoteCheck === "NOT in transcript")
        console.error(`${id} ${x.field}: ${x.status}  expected=${JSON.stringify(x.expected)} got=${JSON.stringify(x.got)} ${x.quoteCheck}`);
      out.push([id, s.accuracy, s.match, s.wrong, s.missed, s.made_up, s.bad_quotes, s.missing_fields].join(","));
    }
    console.log(out.join("\n"));
  }
})(this);
