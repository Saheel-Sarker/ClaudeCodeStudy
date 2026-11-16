// Builds slides/progress_update.pptx (2-slide progress update).
// Every number on slide 1 is computed from replication/out/*.csv; nothing is typed in by hand,
// except the paper's figures, which are quoted from proposal.tex (marked as such on the slide).
// Usage: NODE_PATH=<dir with node_modules/pptxgenjs> node slides/make_progress_slides.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const root = path.resolve(__dirname, "..");
function readCsv(p) {
  const [head, ...lines] = fs.readFileSync(p, "utf8").trim().split(/\r?\n/);
  const cols = head.split(",").map((s) => s.replace(/"/g, ""));
  return lines.map((l) => {
    const v = l.split(",").map((s) => s.replace(/"/g, ""));
    return Object.fromEntries(cols.map((c, i) => [c, v[i]]));
  });
}
const dyn = readCsv(path.join(root, "replication/out/dynamic_estimates.csv"));
const sta = readCsv(path.join(root, "replication/out/static_estimates.csv"));
const pct = (b) => (Math.exp(+b) - 1) * 100; // outcomes are log(x+1): percent effect = exp(beta) - 1

// ---- slide 1 numbers ----
const T = [-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6];
const row = (t) => dyn.find((r) => r.outcome === "lines_added" && r.term === String(t));
const pick = (f) => T.map((t) => (t === -1 ? 0 : +pct(row(t)[f]).toFixed(1))); // t=-1 is the reference period
const est = pick("estimate"), lo = pick("conf.low"), hi = pick("conf.high");
const st = (o) => sta.find((r) => r.outcome === o);
const f1 = (b) => `+${pct(b).toFixed(1)}%`;
console.log("t=0 lines added:", est[6], "t=1:", est[7], "warnings:", f1(st("quality_warnings").estimate),
  "complexity:", f1(st("cognitive_complexity").estimate));

// ---- palette / type ----
const INK = "22303C", MUTED = "5F6B77", ACCENT = "C4623A", TEAL = "2F6F73", TINT = "F3F0EC", WHITE = "FFFFFF";
const FONT = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "CISC 834 progress update";

const title = (s, text) =>
  s.addText(text, { x: 0.5, y: 0.3, w: 9, h: 0.7, fontFace: FONT, fontSize: 28, bold: true, color: INK, margin: 0, isTextBox: true, objectName: "Title" });

// ================= SLIDE 1 =================
{
  const s = pres.addSlide();
  s.background = { color: WHITE };
  title(s, "Step 1 done: we reproduce the Cursor study");

  s.addText("Lines added, effect of adoption by month (authors' Cursor data)", {
    x: 0.5, y: 1.1, w: 5.4, h: 0.3, fontFace: FONT, fontSize: 14, bold: true, color: INK, margin: 0, isTextBox: true, objectName: "Chart title" });
  s.addChart(pres.charts.LINE, [
    { name: "Estimate", labels: T.map(String), values: est },
    { name: "95% CI low", labels: T.map(String), values: lo },
    { name: "95% CI high", labels: T.map(String), values: hi },
  ], {
    x: 0.4, y: 1.4, w: 5.6, h: 3.3,
    chartColors: [ACCENT, MUTED, MUTED], lineSize: 2, lineDataSymbolSize: 6,
    catAxisLabelFontFace: FONT, valAxisLabelFontFace: FONT, catAxisLabelFontSize: 11, valAxisLabelFontSize: 11,
    catAxisLabelColor: MUTED, valAxisLabelColor: MUTED,
    valAxisMinVal: -100, valAxisMaxVal: 400, valAxisMajorUnit: 100, valAxisLabelFormatCode: '0"%"',
    valGridLine: { color: "E3E0DB", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontFace: FONT, legendFontSize: 11, legendColor: MUTED,
    showCatAxisTitle: true, catAxisTitle: "Months since adoption (t = -1 is the reference)",
    catAxisTitleFontFace: FONT, catAxisTitleFontSize: 11, catAxisTitleColor: MUTED,
    objectName: "Lines-added event study",
  });

  // paper vs ours
  s.addText("Paper vs our rerun", { x: 6.3, y: 1.1, w: 3.2, h: 0.3, fontFace: FONT, fontSize: 14, bold: true, color: INK, margin: 0, isTextBox: true, objectName: "Table title" });
  const h = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: INK }, fontFace: FONT, fontSize: 12 } });
  const c = (t, o = {}) => ({ text: t, options: { fontFace: FONT, fontSize: 12, color: INK, fill: { color: TINT }, ...o } });
  s.addTable([
    [h("Effect"), h("Paper"), h("Ours")],
    [c("Warnings"), c("+30.3%"), c(f1(st("quality_warnings").estimate), { bold: true })],
    [c("Complexity"), c("+41.6%"), c(f1(st("cognitive_complexity").estimate), { bold: true })],
    [c("Lines added, t=0"), c("~+281%*"), c(`+${est[6].toFixed(1)}%`, { bold: true, color: ACCENT })],
  ], { x: 6.3, y: 1.45, w: 3.2, colW: [1.4, 0.9, 0.9], rowH: 0.36, border: { type: "solid", pt: 1, color: WHITE }, valign: "middle", objectName: "Paper vs ours" });

  s.addText([
    { text: "Matches within rounding, except one open gap.", options: { bold: true, breakLine: true } },
    { text: "Our static table equals the authors' own notebook output to 3 decimals. The gain fades by t=2, as in the paper.", options: {} },
  ], { x: 6.3, y: 3.1, w: 3.2, h: 1.5, fontFace: FONT, fontSize: 13, color: INK, margin: 0, valign: "top", isTextBox: true, paraSpaceAfter: 4, objectName: "Takeaway" });

  s.addText("*Paper figures quoted from my proposal; not yet checked against its Table 2. Setup: pinned R 4.3.3 Docker image, Borusyak imputation DiD, effects are exp(beta) - 1.",
    { x: 0.5, y: 4.95, w: 9, h: 0.45, fontFace: FONT, fontSize: 10, color: MUTED, margin: 0, valign: "top", isTextBox: true, objectName: "Footnote" });
}

// ================= SLIDE 2 =================
{
  const s = pres.addSlide();
  s.background = { color: WHITE };
  title(s, "Next: Claude Code data and RQ3 windows");

  s.addText("RQ3 windows fixed in advance (committed and pushed before any outcome was computed)", {
    x: 0.5, y: 1.05, w: 9, h: 0.3, fontFace: FONT, fontSize: 14, bold: true, color: INK, margin: 0, isTextBox: true, objectName: "Timeline title" });
  const W = [
    { n: "W1", d: "Mar 1 to Sep 28, 2025", m: "Claude 3.7, 4, 4.1", fill: "E7DDD5" },
    { n: "W2", d: "Sep 29, 2025 to Feb 4, 2026", m: "Sonnet 4.5, Opus 4.5", fill: "F0C9B6" },
    { n: "W3", d: "Feb 5 to Jun 1, 2026", m: "Opus 4.6 to 4.8", fill: "E3A383" },
  ];
  W.forEach((w, i) => {
    const x = 0.5 + i * 3.05;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.4, w: 2.9, h: 0.95, fill: { color: w.fill }, line: { color: w.fill, width: 0 }, objectName: `${w.n} box` });
    s.addText([
      { text: `${w.n}  ${w.d}`, options: { bold: true, breakLine: true } },
      { text: `Models available: ${w.m}`, options: {} },
    ], { x: x + 0.1, y: 1.4, w: 2.7, h: 0.95, fontFace: FONT, fontSize: 12, color: INK, margin: 0, valign: "middle", isTextBox: true, objectName: `${w.n} text` });
  });
  s.addText("Question: do later windows show smaller quality degradation, or a velocity gain that lasts past 2 months? (Windows are a proxy; the model used is not observed.)", {
    x: 0.5, y: 2.45, w: 9, h: 0.5, fontFace: FONT, fontSize: 12, color: MUTED, margin: 0, valign: "top", isTextBox: true, objectName: "RQ3 note" });

  // two columns
  const col = (x, head, items, name) => {
    s.addShape(pres.shapes.RECTANGLE, { x, y: 3.05, w: 4.4, h: 2.15, fill: { color: TINT }, line: { color: TINT, width: 0 }, objectName: `${name} card` });
    s.addText(head, { x: x + 0.15, y: 3.12, w: 4.1, h: 0.3, fontFace: FONT, fontSize: 14, bold: true, color: TEAL, margin: 0, isTextBox: true, objectName: `${name} head` });
    s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
      { x: x + 0.15, y: 3.45, w: 4.1, h: 1.7, fontFace: FONT, fontSize: 12, color: INK, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true, objectName: `${name} body` });
  };
  col(0.5, "Where I am stuck", [
    "Only 9 of 300 sampled repos passed the eligibility filters, so a window may end up with few repos.",
    "Month-1 lines added: +284.7% ours vs ~+281%. Rounding, version or definition? Cause unknown.",
    "Not yet tested: the SonarQube scan on Windows.",
  ], "Stuck");
  col(5.1, "Questions for you", [
    "Windows with under 50 treated repos get merged (pre-registered). Is 50 reasonable?",
    "How long should I chase the 3.7-point gap before moving on?",
    "If the sample is small, is reporting RQ3 as a trend only acceptable?",
  ], "Questions");
}

const out = path.join(root, "slides", "progress_update.pptx");
pres.writeFile({ fileName: out }).then(async (f) => {
  // pptxgenjs writes directory entries into the zip; cloud viewers (OneDrive) reject them. Rewrite without them.
  const JSZip = require("jszip");
  const zin = await JSZip.loadAsync(fs.readFileSync(f));
  const zout = new JSZip();
  for (const [name, entry] of Object.entries(zin.files)) if (!entry.dir) zout.file(name, await entry.async("nodebuffer"), { createFolders: false });
  fs.writeFileSync(f, await zout.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("wrote", f);
});
