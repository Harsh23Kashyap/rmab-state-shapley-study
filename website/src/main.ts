import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Cell { seed: number; init: number; normalized: Record<string, number>; first_divergence: number | null }
type Reward = "subset" | "max" | "probability" | "linear";

const PREFS_KEY = "global-rewards-shapley-prefs";
const REWARD_NAMES: Record<Reward, string> = { subset: "Subset", max: "Max", probability: "Probability", linear: "Linear" };
const POLICY_NAMES: Record<string, string> = {
  random: "Random", vanilla: "Vanilla Whittle", greedy: "Greedy", linear_whittle: "Linear-Whittle",
  shapley_whittle: "Shapley-Whittle, pessimistic", state_shapley_whittle: "Shapley-Whittle, state-conditioned",
};
const SAVED = { reward: "subset" as Reward, seed: 1000, init: 1 };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

let data: StudyData;
let reward: Reward = "subset";
let selected = { seed: SAVED.seed, init: SAVED.init };
let playback: Playback | undefined;
let wired = false;

const fmt = (v: number, digits: number) => v.toFixed(digits);
const signed = (v: number, digits: number) => (v > 0 ? "+" : v < 0 ? "-" : "") + Math.abs(v).toFixed(digits);
const cellsFor = (r: Reward) => (data.cells as Record<Reward, Cell[]>)[r];
const diff = (c: Cell) => c.normalized.state_shapley_whittle - c.normalized.shapley_whittle;
const seeds = () => [...new Set(cellsFor(reward).map((c) => c.seed))];

function fillClaims(): void {
  const byId = new Map(data.claims.map((c) => [c.id, c.text]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => { el.textContent = byId.get(el.dataset.claim!) ?? ""; });
}

function pairs(target: HTMLElement, rows: [string, string][]): void {
  target.replaceChildren(...rows.flatMap(([k, v]) => {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v;
    return [dt, dd];
  }));
}

function renderSaved(): void {
  const cell = cellsFor(SAVED.reward).find((c) => c.seed === SAVED.seed && c.init === SAVED.init)!;
  const d = data.digits as number;
  $("#saved-where").textContent = `${REWARD_NAMES[SAVED.reward]} reward, seed ${SAVED.seed}, initial state ${SAVED.init}`;
  pairs($("#saved-values"), [
    [POLICY_NAMES.state_shapley_whittle, fmt(cell.normalized.state_shapley_whittle, d)],
    [POLICY_NAMES.shapley_whittle, fmt(cell.normalized.shapley_whittle, d)],
    [POLICY_NAMES.linear_whittle, fmt(cell.normalized.linear_whittle, d)],
    ["State-conditioned minus pessimistic", signed(diff(cell), d)],
  ]);
}

function renderGrid(): void {
  const d = data.digits as number;
  const rows = cellsFor(reward);
  const max = Math.max(...rows.map((c) => Math.abs(diff(c))), 1e-9);
  const grid = $("#grid");
  const head = document.createElement("div");
  head.className = "grid-row grid-head";
  head.append(Object.assign(document.createElement("span"), { textContent: "Seed" }));
  for (let i = 0; i < 5; i++) head.append(Object.assign(document.createElement("span"), { textContent: `s${i}` }));
  const body = seeds().map((seed) => {
    const row = document.createElement("div");
    row.className = "grid-row";
    row.dataset.seed = String(seed);
    row.append(Object.assign(document.createElement("span"), { className: "seed", textContent: String(seed) }));
    for (const c of rows.filter((r) => r.seed === seed)) {
      const v = diff(c);
      const b = document.createElement("button");
      b.type = "button";
      b.className = "crate" + (c.first_divergence === null ? " struck" : "");
      b.dataset.seed = String(c.seed);
      b.dataset.init = String(c.init);
      const t = Math.min(1, Math.abs(v) / max);
      b.style.setProperty("--t", t.toFixed(3));
      b.dataset.sign = v > 0 ? "pos" : v < 0 ? "neg" : "zero";
      b.setAttribute("aria-label", `Seed ${c.seed}, initial state ${c.init}: difference ${signed(v, d)}${c.first_divergence === null ? ", never diverged on replicate 0" : ""}`);
      b.setAttribute("aria-pressed", String(c.seed === selected.seed && c.init === selected.init));
      b.addEventListener("click", () => select(c.seed, c.init));
      row.append(b);
    }
    return row;
  });
  grid.replaceChildren(head, ...body);
  const struck = rows.filter((c) => c.first_divergence === null).length;
  $("#grid-caption").textContent = `${REWARD_NAMES[reward]} reward: ${rows.length} cells, ${struck} never diverged on replicate 0. Shade scales to the largest absolute difference on this reward.`;
}

function renderCase(): void {
  const d = data.digits as number;
  const cell = cellsFor(reward).find((c) => c.seed === selected.seed && c.init === selected.init)!;
  $("#case-title").textContent = `${REWARD_NAMES[reward]} reward, seed ${cell.seed}, initial state ${cell.init}`;
  pairs($("#case-values"), (data.policies as string[]).map((p) => [POLICY_NAMES[p], fmt(cell.normalized[p], d)] as [string, string]));
  $("#case-divergence").textContent = cell.first_divergence === null
    ? "The two Shapley-Whittle policies never chose a different set of arms in the replay of replicate 0."
    : `The two Shapley-Whittle policies first chose a different set of arms at step ${cell.first_divergence} of the replay of replicate 0.`;
  renderCompare();
}

function compareValue(): { a: string; b: string; difference: number } {
  const cell = cellsFor(reward).find((c) => c.seed === selected.seed && c.init === selected.init)!;
  const a = $<HTMLSelectElement>("#cmp-a").value, b = $<HTMLSelectElement>("#cmp-b").value;
  const d = data.digits as number;
  return { a, b, difference: Number((cell.normalized[a] - cell.normalized[b]).toFixed(d)) };
}

function renderCompare(): void {
  const c = compareValue();
  $("#compare-result").textContent = `${POLICY_NAMES[c.a]} minus ${POLICY_NAMES[c.b]}: ${signed(c.difference, data.digits as number)} normalized reward in this cell`;
}

function select(seed: number, init: number): void {
  selected = { seed, init };
  document.querySelectorAll<HTMLButtonElement>(".crate").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === seed && Number(b.dataset.init) === init)));
  renderCase();
}

function setReward(r: Reward): void {
  reward = r;
  writePrefs(PREFS_KEY, { reward });
  document.querySelectorAll<HTMLButtonElement>("[data-reward]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.reward === r)));
  playback?.reset();
  renderGrid();
  renderCase();
}

function setupOnce(): void {
  if (wired) return;
  wired = true;
  const opts = (data.policies as string[]).map((p) => `<option value="${p}">${POLICY_NAMES[p]}</option>`).join("");
  $<HTMLSelectElement>("#cmp-a").innerHTML = opts;
  $<HTMLSelectElement>("#cmp-b").innerHTML = opts;
  $<HTMLSelectElement>("#cmp-a").value = "state_shapley_whittle";
  $<HTMLSelectElement>("#cmp-b").value = "shapley_whittle";
  $("#cmp-a").addEventListener("change", renderCompare);
  $("#cmp-b").addEventListener("change", renderCompare);
  document.querySelectorAll<HTMLButtonElement>("[data-reward]").forEach((b) => b.addEventListener("click", () => setReward(b.dataset.reward as Reward)));
  $("#open-inspector").addEventListener("click", () => { setTimeout(() => $("#inspector").focus(), 0); });
  $("#export").addEventListener("click", () => {
    const cell = cellsFor(reward).find((c) => c.seed === selected.seed && c.init === selected.init)!;
    downloadJson("case-card.json", { kind: "case-card", reward, seed: cell.seed, init: cell.init, normalized: cell.normalized, first_divergence: cell.first_divergence, compare: compareValue() }, data, ["C1", "C3", "C10"]);
  });
  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), state = $("#playstate");
  const syncMotion = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; state.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playback = new Playback(18, 600, (i) => {
    const seed = seeds()[i];
    document.querySelectorAll<HTMLElement>(".grid-row[data-seed]").forEach((r) => r.classList.toggle("lit", Number(r.dataset.seed) === seed));
    if (seed !== undefined) select(seed, selected.init);
  }, (s) => { state.textContent = s; });
  play.addEventListener("click", () => playback!.play());
  pause.addEventListener("click", () => playback!.pause());
}

function render(d: StudyData): void {
  data = d;
  const saved = readPrefs<{ reward: string }>(PREFS_KEY, { reward: "subset" });
  reward = (saved.reward in REWARD_NAMES ? saved.reward : "subset") as Reward;
  fillClaims();
  renderSaved();
  setupOnce();
  document.querySelectorAll<HTMLButtonElement>("[data-reward]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.reward === reward)));
  renderGrid();
  renderCase();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const loaded = await loadData();
    if (typeof loaded.cells !== "object" || loaded.cells === null || !Array.isArray(loaded.policies)) throw new Error("unexpected data shape");
    render(loaded);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
