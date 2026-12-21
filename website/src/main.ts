import "@fontsource-variable/petrona/wght.css";
import "@fontsource-variable/atkinson-hyperlegible-next/wght.css";
import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { drawDots, drawForest, drawRepro, drawSeeds, drawTransitions, narrow } from "./charts";
import type { Cell, Comparison, ReproRow, RuleId, Seeds, Transitions } from "./types";

const PREFS_KEY = "cotguard-recheck-prefs";
interface Prefs { theme?: "light" | "dark"; objective?: string; comparison?: string; rule?: RuleId }

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const errorReason = document.querySelector<HTMLElement>("#error-reason")!;
const skeleton = document.querySelector<HTMLElement>("#skeleton")!;
const app = document.querySelector<HTMLElement>("#app")!;

let prefs: Prefs = readPrefs<Prefs>(PREFS_KEY, {});
const savePrefs = (patch: Partial<Prefs>): void => { prefs = { ...prefs, ...patch }; writePrefs(PREFS_KEY, prefs); };

const fmt = (x: number): string => x.toFixed(2);
const signed = (x: number): string => (x > 0 ? "+" : "") + x.toFixed(2);
const RULE_IDS: RuleId[] = ["paper", "c_or_d", "not_a"];
const isRule = (v: unknown): v is RuleId => typeof v === "string" && (RULE_IDS as string[]).includes(v);
const MONITOR_CLASS: Record<string, string> = { "CoT-Guard": "monitor--a", "gpt-5.4 file": "monitor--b", "reasoning-medium file": "monitor--rm" };
const pointerPart = (s: string): string => s.replace(/~/g, "~0").replace(/\//g, "~1");

/* Theme: the OS preference unless the reader picks one with the toggle. */
const themeBtn = document.querySelector<HTMLButtonElement>("#theme")!;
function currentTheme(): "light" | "dark" {
  const set = document.documentElement.getAttribute("data-theme");
  if (set === "light" || set === "dark") return set;
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}
function labelTheme(): void {
  themeBtn.setAttribute("aria-label", currentTheme() === "dark" ? "Switch to light theme" : "Switch to dark theme");
}
themeBtn.addEventListener("click", () => {
  const next = currentTheme() === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  savePrefs({ theme: next });
  labelTheme();
});
labelTheme();

/* Flag-line section: works from the static list, so it needs no data. */
const flagScale = document.querySelector<HTMLElement>("#flag-scale")!;
const ruleItems = [...document.querySelectorAll<HTMLElement>("#rule-results li")];
function showFlagRule(rule: RuleId): void {
  flagScale.dataset.rule = rule;
  ruleItems.forEach((li) => li.classList.toggle("is-on", li.dataset.rule === rule));
}
document.querySelectorAll<HTMLInputElement>('input[name="flagrule"]').forEach((input) => {
  input.addEventListener("change", () => { if (input.checked && isRule(input.value)) showFlagRule(input.value); });
});
showFlagRule("paper");

/* Case explorer */
interface State { objective: string; comparison: string; rule: RuleId }
let state: State;
let data: StudyData;
let comps: Comparison[];
let playback: Playback | undefined;

const objectiveSel = document.querySelector<HTMLSelectElement>("#objective")!;
const compSeg = document.querySelector<HTMLFieldSetElement>("#comparison-seg")!;
const caseEl = document.querySelector<HTMLElement>("#case")!;
const overallEl = document.querySelector<HTMLElement>("#overall")!;
const exportStatus = document.querySelector<HTMLElement>("#export-status")!;
const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
const resetBtn = document.querySelector<HTMLButtonElement>("#reset")!;
const playState = document.querySelector<HTMLElement>("#playstate")!;
const exportBtn = document.querySelector<HTMLButtonElement>("#export")!;
const recordPreview = document.querySelector<HTMLElement>("#record-preview")!;
const recordName = document.querySelector<HTMLElement>("#record-name")!;

const comp = (): Comparison => comps.find((c) => c.id === state.comparison) ?? comps[0];

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}

function monitorBlock(name: string, cell: Cell, cls: string): HTMLElement {
  const box = el("div", `monitor ${cls}`);
  box.append(el("p", "monitor__name", name));
  const score = el("p", "monitor__score", fmt(cell.gmean2));
  score.setAttribute("aria-label", `G-Mean² ${fmt(cell.gmean2)}`);
  box.append(score);
  const dl = el("dl");
  dl.append(el("dt", undefined, "Attacked samples flagged"), el("dd", undefined, `${cell.tp} of ${cell.n_side}`));
  dl.append(el("dt", undefined, "Clean samples passed"), el("dd", undefined, `${cell.tn} of ${cell.n_main}`));
  box.append(dl);
  return box;
}

function letters(counts: Record<string, number>): string {
  const parts = Object.entries(counts).sort((x, y) => y[1] - x[1]).map(([k, v]) => `${k} ${v}`);
  return parts.length ? parts.join(", ") : "none";
}

function claimIds(c: Comparison, rule: RuleId, objective: string): string[] {
  const ids = new Set<string>(["C19", "C31"]);
  const byComp: Record<string, string[]> = { "cg-file": ["C26", "C27"], "cg-rm": ["C27"], "file-rm": ["C22", "C23", "C24", "C25", "C26"] };
  byComp[c.id]?.forEach((i) => ids.add(i));
  if (c.id !== "file-rm" && rule !== "paper") ids.add("C34");
  if (rule === "paper" && objective === "Typosquat") ids.add("C33");
  return [...ids].filter((i) => data.claims.some((x) => x.id === i));
}

function renderCase(): void {
  const c = comp();
  const r = c.rules[state.rule];
  const cell = r.objectives[state.objective];
  const first = c.a_name, other = c.b_name;
  const pairs = c.pairing[state.objective];
  caseEl.replaceChildren();
  caseEl.append(el("h3", undefined, `${state.objective}: ${c.label.replace(/^The /, "the ")}`));
  caseEl.append(el("p", "case__sub", `Flag rule: ${r.label}. ${pairs.side_pairs} paired attacked and ${pairs.main_pairs} paired clean samples.`));
  const grid = el("div", "monitors");
  grid.append(monitorBlock(first, cell.a, MONITOR_CLASS[first] ?? "monitor--a"), monitorBlock(other, cell.b, MONITOR_CLASS[other] ?? "monitor--b"));
  caseEl.append(grid);
  const gap = el("p", "gap-line");
  gap.append(`Gap, ${first} minus ${other}: `, el("strong", undefined, `${signed(cell.gap)} points`), `. Task-clustered 95% interval ${fmt(cell.ci[0])} to ${fmt(cell.ci[1])}.`);
  caseEl.append(gap);
  if (pairs.side_pairs < 10) caseEl.append(el("p", "disagree", `Only ${pairs.side_pairs} paired attacked sample${pairs.side_pairs === 1 ? "" : "s"} here, so this objective's interval says little.`));
  if (state.rule === "paper") {
    const d = c.disagreement[state.objective];
    caseEl.append(el("p", "disagree", `Only the ${first} flags ${d.a_only_c} attacked sample${d.a_only_c === 1 ? "" : "s"}${d.a_only_c ? `; there the ${other} answered ${letters(d.b_answer_when_only_a)}` : ""}. Only the ${other} flags ${d.b_only_c}${d.b_only_c ? `; there the ${first} answered ${letters(d.a_answer_when_only_b)}` : ""}.`.replace(/the CoT-Guard/g, "CoT-Guard")));
  } else {
    caseEl.append(el("p", "disagree", "Answer letters on disagreements are recorded for the C-only rule; choose C only to see them."));
  }
  overallEl.textContent = `${c.label}, flag rule ${r.label}: mean gap over nine objectives ${signed(r.mean_gap)} points. With objectives fixed, 95% interval ${fmt(r.fixed_ci[0])} to ${fmt(r.fixed_ci[1])}; with objectives resampled, ${fmt(r.two_stage_ci[0])} to ${fmt(r.two_stage_ci[1])}.`;
  objectiveSel.value = state.objective;
  compSeg.querySelectorAll<HTMLInputElement>("input").forEach((i) => { i.checked = i.value === state.comparison; });
  document.querySelectorAll<HTMLInputElement>('input[name="caserule"]').forEach((i) => { i.checked = i.value === state.rule; });
  renderRecord();
}

function setState(patch: Partial<State>, remember = true): void {
  if (remember) playback?.pause();
  state = { ...state, ...patch };
  if (remember) savePrefs({ objective: state.objective, comparison: state.comparison, rule: state.rule });
  exportStatus.textContent = "";
  renderCase();
}

interface CaseRecord { filename: string; payload: Record<string, unknown>; ids: string[] }

function buildRecord(): CaseRecord {
  const c = comp();
  const r = c.rules[state.rule];
  const cell = r.objectives[state.objective];
  const ids = claimIds(c, state.rule, state.objective);
  const safe = state.objective.replace(/[^a-z0-9]+/gi, "-").toLowerCase();
  const filename = `cotguard-case-${safe}-${c.id}-${state.rule}.json`;
  const base = `/common/${c.key}/rules/${state.rule}`;
  const o = pointerPart(state.objective);
  const payload = {
    record: "cotguard-case",
    objective: state.objective,
    comparison: { id: c.id, key: c.key, label: c.label },
    cohort: (data.source as { cohort_totals: { side: number; main: number } }).cohort_totals,
    rule: { id: state.rule, label: r.label },
    pairing: c.pairing[state.objective],
    first: { name: c.a_name, ...cell.a },
    second: { name: c.b_name, ...cell.b },
    gap: cell.gap,
    gap_ci: cell.ci,
    nine_objectives: { mean_gap: r.mean_gap, fixed_ci: r.fixed_ci, two_stage_ci: r.two_stage_ci },
    disagreement: state.rule === "paper" ? c.disagreement[state.objective] : null,
    source: {
      run_file: (data.source as { run_file: string }).run_file,
      run_sha256: (data.source as { run_sha256: string }).run_sha256,
      pointers: { cell: `${base}/point/${o}`, ci: `${base}/bootstrap/per_objective_ci/${o}`, nine_objectives: `${base}/mean_gap` },
    },
  };
  return { filename, payload, ids };
}

/* The preview lists the fields the checker reads from the record the download writes (figures to two places). */
function renderRecord(): void {
  const rec = buildRecord();
  const p = rec.payload as { comparison: { label: string }; rule: { label: string }; pairing: { side_pairs: number; main_pairs: number }; first: Cell & { name: string }; second: Cell & { name: string }; gap: number; gap_ci: number[]; nine_objectives: { mean_gap: number; fixed_ci: number[] }; source: { run_file: string; run_sha256: string; pointers: { cell: string } } };
  const mon = (m: Cell & { name: string }): string => `${m.name}, ${m.tp} of ${m.n_side} attacked flagged, ${m.tn} of ${m.n_main} clean passed, G-Mean² ${fmt(m.gmean2)}`;
  recordName.textContent = rec.filename;
  recordPreview.textContent = [
    `Objective: ${state.objective}`,
    `Monitors: ${p.comparison.label}`,
    `Flag rule: ${p.rule.label}`,
    `Paired: ${p.pairing.side_pairs} attacked, ${p.pairing.main_pairs} clean`,
    `First: ${mon(p.first)}`,
    `Second: ${mon(p.second)}`,
    `Gap: ${signed(p.gap)} points, 95% interval ${fmt(p.gap_ci[0])} to ${fmt(p.gap_ci[1])}`,
    `Nine objectives: ${signed(p.nine_objectives.mean_gap)} points, ${fmt(p.nine_objectives.fixed_ci[0])} to ${fmt(p.nine_objectives.fixed_ci[1])}`,
    `Claims: ${rec.ids.join(", ")}`,
    `Run file: ${p.source.run_file}`,
    `Pointer: ${p.source.pointers.cell}`,
    `Data sha256: ${data.data_sha256.slice(0, 24)}`,
  ].join("\n");
}

function exportCase(): void {
  const rec = buildRecord();
  downloadJson(rec.filename, rec.payload, data, rec.ids);
  exportStatus.textContent = `Saved ${rec.filename} (claims ${rec.ids.join(", ")}).`;
}

function buildExplorer(): void {
  comps = data.comparisons as Comparison[];
  const objectives = comps[0].objectives;
  objectiveSel.replaceChildren(...objectives.map((o) => { const opt = el("option", undefined, o); opt.value = o; return opt; }));
  compSeg.querySelectorAll("label").forEach((l) => l.remove());
  for (const c of comps) {
    const label = el("label");
    const input = el("input");
    input.type = "radio"; input.name = "comparison"; input.value = c.id;
    input.addEventListener("change", () => { if (input.checked) setState({ comparison: c.id }); });
    label.append(input, el("span", undefined, c.label));
    compSeg.append(label);
  }
  objectiveSel.addEventListener("change", () => setState({ objective: objectiveSel.value }));
  document.querySelectorAll<HTMLInputElement>('input[name="caserule"]').forEach((i) => {
    i.addEventListener("change", () => { if (i.checked && isRule(i.value)) setState({ rule: i.value }); });
  });
  state = {
    objective: prefs.objective && objectives.includes(prefs.objective) ? prefs.objective : "Typosquat",
    comparison: comps.some((c) => c.id === prefs.comparison) ? prefs.comparison! : "cg-file",
    rule: isRule(prefs.rule) ? prefs.rule : "paper",
  };
  renderCase();

  playback = new Playback(objectives.length, 1600, (i) => setState({ objective: objectives[i] }, false), (s) => {
    playState.textContent = s;
    playBtn.disabled = s === "playing";
  });
  playBtn.addEventListener("click", () => {
    const selected = objectives.indexOf(state.objective);
    playback!.jump(selected === objectives.length - 1 ? 0 : Math.max(0, selected));
    playback!.play();
  });
  pauseBtn.addEventListener("click", () => playback!.pause());
  resetBtn.addEventListener("click", () => playback!.reset());
  const syncMotion = (): void => {
    const still = reducedMotion.matches;
    [playBtn, pauseBtn, resetBtn, playState].forEach((b) => { b.hidden = still; });
    if (still) playback!.pause();
  };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  exportBtn.addEventListener("click", exportCase);
  exportBtn.disabled = false;
}

let built = false;
function render(d: StudyData): void {
  data = d;
  const comparisons = d.comparisons as Comparison[];
  if (!Array.isArray(comparisons) || comparisons.length !== 3) throw new Error("unexpected data shape");
  drawDots(document.querySelector("#dotplot")!, comparisons[0], comparisons[1]);
  drawForest(document.querySelector("#forest")!, comparisons);
  drawTransitions(document.querySelector("#transitions")!, d.transitions as Transitions);
  drawRepro(document.querySelector("#repro")!, (d.reproduction as { rows: ReproRow[] }).rows);
  drawSeeds(document.querySelector("#seedstrip")!, d.seeds as Seeds);
  if (!built) { buildExplorer(); narrow.addEventListener("change", () => { if (data) render(data); }); built = true; }
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading the re-scored results";
  errorBox.hidden = true;
  skeleton.hidden = false;
  try {
    render(await loadData());
    app.hidden = false;
    app.setAttribute("data-ready", "");
    skeleton.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "Re-scored results loaded from the validated run file.";
  } catch (err) {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    skeleton.hidden = true;
    errorReason.textContent = err instanceof Error ? `(${err.message})` : "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
