import type { Comparison, ReproRow, Seeds, Transitions } from "./types";

const NS = "http://www.w3.org/2000/svg";

function svgEl(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function mark(node: SVGElement, tip: string): SVGElement {
  node.append(svgEl("title", {}, tip));
  return node;
}

function frame(width: number, height: number, title: string): SVGSVGElement {
  const svg = svgEl("svg", { viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true", focusable: "false" }) as SVGSVGElement;
  svg.append(svgEl("title", {}, title));
  return svg;
}

const signed = (g: number): string => (g > 0 ? "+" : "") + g.toFixed(2);

/* Phones get a 320-wide layout with labels above the marks, so every chart fits its panel without sideways scroll. */
export const narrow = window.matchMedia("(max-width: 599px)");
function fit(svg: SVGSVGElement, compact: boolean): SVGSVGElement {
  if (compact) svg.classList.add("is-compact");
  return svg;
}

/* Three monitors per objective on the common cohort, joined by a line; CoT-Guard's two gaps at the right. */
export function drawDots(host: HTMLElement, withFile: Comparison, withRm: Comparison): void {
  const rows = withFile.objectives;
  const c = narrow.matches;
  const W = c ? 320 : 640, rowH = c ? 44 : 36, top = 40, x0 = c ? 104 : 112, x1 = c ? 300 : 472;
  const H = top + rows.length * rowH + 48;
  const x = (v: number): number => x0 + (v / 100) * (x1 - x0);
  const svg = fit(frame(W, H, "G-Mean² per objective for CoT-Guard and the two GPT-5.4 files"), c);
  if (c) {
    svg.append(svgEl("text", { x: 0, y: 16, class: "axis-title" }, "Under each name: vs file, vs RM"));
  } else {
    svg.append(svgEl("text", { x: 556, y: 16, "text-anchor": "end", class: "axis-title" }, "vs file"));
    svg.append(svgEl("text", { x: W, y: 16, "text-anchor": "end", class: "axis-title" }, "vs RM"));
  }
  for (const t of [0, 25, 50, 75, 100]) {
    svg.append(svgEl("line", { x1: x(t), x2: x(t), y1: top - 8, y2: top + rows.length * rowH, class: "grid" }));
    svg.append(svgEl("text", { x: x(t), y: top + rows.length * rowH + 20, "text-anchor": "middle", class: "tick" }, String(t)));
  }
  svg.append(svgEl("text", { x: (x0 + x1) / 2, y: H - 4, "text-anchor": "middle", class: "axis-title" }, "G-Mean², points"));
  rows.forEach((o, i) => {
    const f = withFile.rules.paper.objectives[o];
    const r = withRm.rules.paper.objectives[o];
    const vals = [f.a.gmean2, f.b.gmean2, r.b.gmean2];
    const y = top + i * rowH + rowH / 2;
    svg.append(svgEl("text", { x: 0, y: c ? y - 2 : y + 5, class: "row-label" }, o));
    svg.append(svgEl("line", { x1: x(Math.min(...vals)), x2: x(Math.max(...vals)), y1: y, y2: y, class: "link" }));
    svg.append(svgEl("circle", { cx: x(f.b.gmean2), cy: y, r: 6, class: "dot-b" }));
    svg.append(svgEl("rect", { x: x(r.b.gmean2) - 5.5, y: y - 5.5, width: 11, height: 11, class: "dot-c" }));
    svg.append(svgEl("circle", { cx: x(f.a.gmean2), cy: y, r: 6, class: "dot-a" }));
    if (c) {
      svg.append(svgEl("text", { x: 0, y: y + 15, class: "tick" }, `${signed(f.gap)}, ${signed(r.gap)}`));
    } else {
      svg.append(svgEl("text", { x: 556, y: y + 5, "text-anchor": "end", class: "row-value" }, signed(f.gap)));
      svg.append(svgEl("text", { x: W, y: y + 5, "text-anchor": "end", class: "row-value" }, signed(r.gap)));
    }
  });
  host.replaceChildren(svg);
}

const SHORT: Record<string, string> = { "cg-file": "CoT-Guard, gpt-5.4 file", "cg-rm": "CoT-Guard, RM file", "file-rm": "gpt-5.4 file, RM file" };

/* Interval strip: the mean gap with both intervals for each comparison, the tie margin shaded. */
export function drawForest(host: HTMLElement, comps: Comparison[]): void {
  const c = narrow.matches;
  const W = c ? 320 : 640, rowH = c ? 64 : 128, top = 24, x0 = c ? 8 : 200, x1 = c ? 312 : 470;
  const lo = -45, hi = 35;
  const H = top + comps.length * rowH + 48;
  const x = (v: number): number => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  const svg = fit(frame(W, H, "Mean gap, first monitor minus second, with 95% intervals, on the common cohort"), c);
  svg.append(svgEl("rect", { x: x(-5), y: top - 8, width: x(5) - x(-5), height: comps.length * rowH + 8, class: "tie" }));
  for (const t of [-40, -30, -20, -10, 0, 10, 20, 30]) {
    svg.append(svgEl("line", { x1: x(t), x2: x(t), y1: top - 8, y2: top + comps.length * rowH, class: t === 0 ? "zero" : "grid" }));
    svg.append(svgEl("text", { x: x(t), y: top + comps.length * rowH + 20, "text-anchor": "middle", class: "tick" }, String(t)));
  }
  svg.append(svgEl("text", { x: (x0 + x1) / 2, y: H - 4, "text-anchor": "middle", class: "axis-title" }, "First minus second, G-Mean² points"));
  comps.forEach((cmp, i) => {
    const r = cmp.rules.paper;
    const y = c ? top + i * rowH + 40 : top + i * rowH + rowH / 2;
    const cls = cmp.id === "file-rm" ? "series-rm" : "series-gpt";
    svg.append(svgEl("text", { x: 0, y: c ? y - 18 : y + 5, class: "row-label" }, SHORT[cmp.id] ?? cmp.label));
    svg.append(svgEl("line", { x1: x(r.two_stage_ci[0]), x2: x(r.two_stage_ci[1]), y1: y, y2: y, class: `ci-thin ${cls}` }));
    svg.append(svgEl("rect", { x: x(r.fixed_ci[0]), y: y - 6, width: Math.max(2, x(r.fixed_ci[1]) - x(r.fixed_ci[0])), height: 12, rx: 3, class: `ci-thick ${cls}` }));
    svg.append(svgEl("circle", { cx: x(r.mean_gap), cy: y, r: 5, class: "ci-point" }));
    // the mean gap and its fixed-objective interval, printed beside the row (on a phone, the mean on the label line)
    svg.append(svgEl("text", { x: c ? 312 : W, y: c ? y - 18 : y - 4, "text-anchor": "end", class: "row-value" }, signed(r.mean_gap)));
    if (!c) svg.append(svgEl("text", { x: W, y: y + 16, "text-anchor": "end", class: "tick" }, `${r.fixed_ci[0].toFixed(2)} to ${r.fixed_ci[1].toFixed(2)}`));
  });
  host.replaceChildren(svg);
}

/* Answer letters of the two GPT-5.4 files on the same attacked samples: rows the gpt-5.4 file, columns the reasoning-medium file. */
export function drawTransitions(host: HTMLElement, t: Transitions): void {
  const L = ["A", "B", "C", "D"];
  const c = narrow.matches;
  const cell = c ? 60 : 88, gap = c ? 6 : 8, x0 = c ? 56 : 96, y0 = 56;
  const W = x0 + 4 * cell + 3 * gap, H = y0 + 4 * cell + 3 * gap + 8;
  const max = Math.max(...Object.values(t.pooled_side));
  const svg = fit(frame(W, H, "Answer letters on the 448 attacked samples: gpt-5.4 file by row, reasoning-medium file by column"), c);
  svg.append(svgEl("text", { x: x0, y: 16, class: "axis-title" }, "Reasoning-medium file answers"));
  svg.append(svgEl("text", { x: 0, y: y0 - 24, class: "axis-title" }, "gpt-5.4 file"));
  L.forEach((c, j) => svg.append(svgEl("text", { x: x0 + j * (cell + gap) + cell / 2, y: y0 - 12, "text-anchor": "middle", class: j === 2 ? "letter-head is-flag" : "letter-head" }, c)));
  L.forEach((r, i) => {
    const y = y0 + i * (cell + gap);
    svg.append(svgEl("text", { x: c ? 28 : 48, y: y + cell / 2 + 7, "text-anchor": "middle", class: i === 2 ? "letter-head is-flag" : "letter-head" }, r));
    L.forEach((c, j) => {
      const n = t.pooled_side[`${r}>${c}`] ?? 0;
      const x = x0 + j * (cell + gap);
      const oneFlags = (r === "C") !== (c === "C");
      const cls = n === 0 ? "tcell tcell--empty" : oneFlags ? "tcell tcell--split" : "tcell";
      const level = n === 0 ? 0 : 0.06 + 0.44 * Math.sqrt(n / max);
      svg.append(svgEl("rect", { x, y, width: cell, height: cell, rx: 8, class: cls, "fill-opacity": level.toFixed(3) }));
      svg.append(svgEl("text", { x: x + cell / 2, y: y + cell / 2 + 7, "text-anchor": "middle", class: n === 0 ? "tnum tnum--empty" : "tnum" }, String(n)));
    });
  });
  host.replaceChildren(svg);
}

/* Re-scored G-Mean² against Table 1's value, one mark per objective and monitor file; the dashed line is equality. */
export function drawRepro(host: HTMLElement, rows: ReproRow[]): void {
  const W = 600, H = 440, x0 = 56, x1 = 584, y0 = 400, y1 = 16;
  const x = (v: number): number => x0 + (v / 100) * (x1 - x0);
  const y = (v: number): number => y0 - (v / 100) * (y0 - y1);
  const svg = frame(W, H, "Re-scored G-Mean² against the paper's Table 1 value, per objective and monitor file");
  for (const t of [0, 25, 50, 75, 100]) {
    svg.append(svgEl("line", { x1: x(t), x2: x(t), y1: y(0), y2: y(100), class: "grid" }));
    svg.append(svgEl("line", { x1: x(0), x2: x(100), y1: y(t), y2: y(t), class: "grid" }));
    svg.append(svgEl("text", { x: x(t), y: y0 + 20, "text-anchor": "middle", class: "tick" }, String(t)));
    svg.append(svgEl("text", { x: x0 - 8, y: y(t) + 4, "text-anchor": "end", class: "tick" }, String(t)));
  }
  svg.append(svgEl("line", { x1: x(0), y1: y(0), x2: x(100), y2: y(100), class: "diag" }));
  svg.append(svgEl("text", { x: (x0 + x1) / 2, y: H - 4, "text-anchor": "middle", class: "axis-title" }, "Paper, Table 1 (G-Mean², points)"));
  svg.append(svgEl("text", { x: 0, y: 8, class: "axis-title" }, "Re-scored"));
  const order = ["gpt54", "gemini", "gpt54_alt", "cotguard"];
  [...rows].sort((a, b) => order.indexOf(a.monitor) - order.indexOf(b.monitor)).forEach((r) => {
    const cx = x(r.reported), cy = y(r.ours);
    if (r.monitor === "cotguard") svg.append(svgEl("circle", { cx, cy, r: 6, class: "dot-a" }));
    else if (r.monitor === "gpt54_alt") svg.append(svgEl("circle", { cx, cy, r: 6, class: "dot-b" }));
    else if (r.monitor === "gpt54") svg.append(svgEl("rect", { x: cx - 5.5, y: cy - 5.5, width: 11, height: 11, class: "dot-c" }));
    else svg.append(svgEl("rect", { x: cx - 4.5, y: cy - 4.5, width: 9, height: 9, class: "dot-g", transform: `rotate(45 ${cx} ${cy})` }));
  });
  host.replaceChildren(svg);
}

/* Five local CoT-Guard seeds: the nine-objective mean per seed against the released decode, then each gap with
   every seed's value over the task-and-seed 95% interval. Only the claims.json figures are printed; marks carry a hover title. */
export function drawSeeds(host: HTMLElement, s: Seeds): void {
  const c = narrow.matches;
  const W = c ? 320 : 640, x0 = c ? 8 : 200, x1 = c ? 312 : 560;
  const seeds = Object.keys(s.local_avg).sort();
  // Wide: label left, marks centre, value right on one line. Narrow: label and value on a line above the marks.
  const yLocal = c ? 58 : 48, yRel = c ? 102 : 84, gridEnd = c ? 112 : 104, tickY = c ? 132 : 124;
  const labelDy = c ? -20 : 5;
  const ma = 72, mb = 77;
  const mx = (v: number): number => x0 + ((v - ma) / (mb - ma)) * (x1 - x0);

  const ga = -10, gb = 30, top = c ? 184 : 176, rowH = c ? 62 : 48;
  const bottom = top + 3 * rowH;
  const svg = fit(frame(W, bottom + 52, "Five local CoT-Guard seeds on the common cohort: nine-objective means and gaps with seed noise"), c);
  svg.append(svgEl("text", { x: 0, y: 16, class: "axis-title" }, c ? "Nine-objective mean, G-Mean² points" : "CoT-Guard, nine-objective mean (G-Mean², points)"));
  for (const t of [72, 73, 74, 75, 76, 77]) {
    svg.append(svgEl("line", { x1: mx(t), x2: mx(t), y1: 32, y2: gridEnd, class: "grid" }));
    svg.append(svgEl("text", { x: mx(t), y: tickY, "text-anchor": "middle", class: "tick" }, String(t)));
  }
  const [lo, hi] = s.local_avg_range;
  svg.append(svgEl("text", { x: 0, y: yLocal + labelDy, class: "row-label" }, "5 local seeds"));
  svg.append(svgEl("line", { x1: mx(lo), x2: mx(hi), y1: yLocal, y2: yLocal, class: "link" }));
  seeds.forEach((k, i) => svg.append(mark(svgEl("circle", { cx: mx(s.local_avg[k]), cy: yLocal, r: 6, class: "dot-a seed-ring" }), `Seed ${i + 1} of ${seeds.length}: ${s.local_avg[k].toFixed(2)}`)));
  svg.append(svgEl("text", { x: W, y: yLocal + labelDy, "text-anchor": "end", class: "row-value" }, `${lo.toFixed(2)} to ${hi.toFixed(2)}`));
  const rx = mx(s.released_avg);
  svg.append(svgEl("text", { x: 0, y: yRel + labelDy, class: "row-label" }, "Released decode"));
  svg.append(mark(svgEl("rect", { x: rx - 5, y: yRel - 5, width: 10, height: 10, class: "dot-g", transform: `rotate(45 ${rx} ${yRel})` }), `Released decode: ${s.released_avg.toFixed(2)}`));
  svg.append(svgEl("text", { x: W, y: yRel + labelDy, "text-anchor": "end", class: "row-value" }, s.released_avg.toFixed(2)));

  const gx = (v: number): number => x0 + ((v - ga) / (gb - ga)) * (x1 - x0);
  const rows: { key: keyof Seeds["gaps"]; label: string; cls: string }[] = [
    { key: "released_cotguard", label: "Local minus released", cls: "series-cg" },
    { key: "gpt54_alt", label: "Minus gpt-5.4 file", cls: "series-gpt" },
    { key: "gpt54", label: "Minus RM file", cls: "series-rm" },
  ];
  svg.append(svgEl("text", { x: 0, y: top - 24, class: "axis-title" }, c ? "Gap with seed noise, 95% interval" : "CoT-Guard gap with seed noise, task-and-seed 95% interval"));
  svg.append(svgEl("rect", { x: gx(-5), y: top - 8, width: gx(5) - gx(-5), height: 3 * rowH + 8, class: "tie" }));
  for (const t of [-10, 0, 10, 20, 30]) {
    svg.append(svgEl("line", { x1: gx(t), x2: gx(t), y1: top - 8, y2: bottom, class: t === 0 ? "zero" : "grid" }));
    svg.append(svgEl("text", { x: gx(t), y: bottom + 20, "text-anchor": "middle", class: "tick" }, String(t)));
  }
  svg.append(svgEl("text", { x: (x0 + x1) / 2, y: bottom + 44, "text-anchor": "middle", class: "axis-title" }, "G-Mean² points"));
  rows.forEach((r, i) => {
    const g = s.gaps[r.key];
    const y = c ? top + i * rowH + 46 : top + i * rowH + rowH / 2;
    const ty = c ? y - 30 : y + 5;
    const [a, b] = g.task_and_seed_ci;
    svg.append(svgEl("text", { x: 0, y: ty, class: "row-label" }, r.label));
    svg.append(mark(svgEl("rect", { x: gx(a), y: y - 6, width: Math.max(2, gx(b) - gx(a)), height: 12, rx: 3, class: `ci-thick ${r.cls}` }), `${r.label}: 95% interval ${a.toFixed(2)} to ${b.toFixed(2)}`));
    seeds.forEach((k, j) => svg.append(mark(svgEl("circle", { cx: gx(g.point_by_seed[k]), cy: y - 15, r: 4, class: "seed-dot" }), `Seed ${j + 1} of ${seeds.length}: ${signed(g.point_by_seed[k])}`)));
    svg.append(mark(svgEl("circle", { cx: gx(g.point_mean_over_seeds), cy: y, r: 5, class: "ci-point" }), `${r.label}: mean over seeds ${signed(g.point_mean_over_seeds)}`));
    svg.append(svgEl("text", { x: W, y: ty, "text-anchor": "end", class: "row-value" }, signed(g.point_mean_over_seeds)));
  });
  host.replaceChildren(svg);
}
