import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Model = "augreg" | "sam";
type Condition = "clean" | "gradient" | "random";
type Fate = "held" | "broken" | "wrong" | "fixed";
interface Claim { id: string; text: string; label: string; display_values: string[] }
interface Case { index: number; file: string; word: string; augreg: Fate; sam: Fate }
interface Figures {
  images: string;
  top1: Record<Model, Record<Condition, string>>;
  drop: Record<Model, Record<"gradient" | "random", string>>;
  gap: Record<"gradient" | "random", string>;
}
interface Study extends StudyData {
  claims: Claim[];
  per_image: Record<Model, Record<Condition, string>>;
  images: { file: string; cls: number }[];
  cases: Case[];
  figures: Figures;
}

const PREFS_KEY = "vit-sam-step-prefs";
const MODELS: Model[] = ["augreg", "sam"];
const CONDITIONS: Condition[] = ["clean", "gradient", "random"];
const MODEL_NAME: Record<Model, string> = { augreg: "AugReg-B/16", sam: "SAM-B/16" };
const CONDITION_NAME: Record<Condition, string> = { clean: "Before the step", gradient: "Gradient step", random: "Random step" };
const FATE_TEXT: Record<Fate, string> = {
  held: "right before the step and after it",
  broken: "right before the step, wrong after it",
  wrong: "wrong before the step and after it",
  fixed: "wrong before the step, right after it",
};
const COLS = 40;
const CELL = 12;
const TILE = 10;

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const shortId = (file: string) => {
  let n = 10;
  while (n < file.length && /^\d+$/.test(file.slice(0, n))) n += 2;
  return file.slice(0, n);
};

function claimBlock(data: Study, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `<p class="claim">${esc(c.text)} <span class="tag">${c.id}, ${esc(c.label)}</span></p>`;
}

function tileSvg(state: "right" | "broken" | "wrong", label: string): string {
  const shape = state === "wrong"
    ? `<rect class="t-hollow" x="3" y="3" width="18" height="18"/>`
    : `<rect class="${state === "broken" ? "t-rust" : "t-ink"}" x="2" y="2" width="20" height="20"/>${state === "broken" ? `<path class="t-cut" d="M5 19 L19 5"/>` : ""}`;
  return `<svg class="tile" viewBox="0 0 24 24" width="24" height="24" role="img" aria-label="${esc(label)}">${shape}</svg>`;
}

function stateOf(data: Study, m: Model, cond: Condition, i: number): "right" | "broken" | "wrong" {
  const before = data.per_image[m].clean[i] === "1";
  const now = data.per_image[m][cond][i] === "1";
  if (now) return "right";
  return before && cond !== "clean" ? "broken" : "wrong";
}

function recordSheet(data: Study, c: Case, headingTag: "h2" | "h3", idPrefix: string): string {
  const rows = MODELS.map((m) => {
    const cells = CONDITIONS.map((cond) => {
      const s = stateOf(data, m, cond, c.index);
      const word = s === "right" ? "right" : s === "broken" ? "broken" : "wrong";
      return `<td>${tileSvg(s, `${MODEL_NAME[m]}, ${CONDITION_NAME[cond]}: ${s === "broken" ? "broken by the step" : word}`)}<span class="cell-word">${word}</span></td>`;
    }).join("");
    return `<tr><th scope="row">${MODEL_NAME[m]}</th>${cells}</tr>`;
  }).join("");
  return `<${headingTag} class="case-title" id="${idPrefix}-title">${esc(c.word)}</${headingTag}>
    <p class="meta">ImageNet-V2 file <code>${shortId(c.file)}</code>, one of the ${data.figures.images} held-out images</p>
    <div class="scroll-region" role="region" aria-label="${idPrefix === "saved" ? "Saved case" : "Selected case"} outcomes, ${esc(c.word)}" tabindex="0">
      <table class="record"><thead><tr><th scope="col"><span class="visually-hidden">Model</span></th>${CONDITIONS.map((c2) => `<th scope="col">${CONDITION_NAME[c2]}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table>
    </div>
    <p class="fates">Under the gradient step, AugReg-B/16 was ${FATE_TEXT[c.augreg]}; SAM-B/16 was ${FATE_TEXT[c.sam]}.</p>`;
}

function platePaths(data: Study, m: Model, cond: Condition): string {
  let ink = "", rust = "", cut = "", hollow = "";
  const n = data.images.length;
  for (let i = 0; i < n; i++) {
    const x = (i % COLS) * CELL + 1, y = Math.floor(i / COLS) * CELL + 1;
    const s = stateOf(data, m, cond, i);
    if (s === "right") ink += `M${x} ${y}h${TILE}v${TILE}h-${TILE}z`;
    else if (s === "broken") { rust += `M${x} ${y}h${TILE}v${TILE}h-${TILE}z`; cut += `M${x + 2} ${y + TILE - 2}L${x + TILE - 2} ${y + 2}`; }
    else hollow += `M${x + 1} ${y + 1}h${TILE - 2}v${TILE - 2}h-${TILE - 2}z`;
  }
  return `<path class="p-ink" d="${ink}"/><path class="p-rust" d="${rust}"/><path class="p-cut" d="${cut}"/><path class="p-hollow" d="${hollow}"/>`;
}

function plateCaption(f: Figures, cond: Condition): string {
  if (cond === "clean") return `Before the step: AugReg-B/16 names ${f.top1.augreg.clean}% of the ${f.images} images correctly and SAM-B/16 ${f.top1.sam.clean}%.`;
  const step = cond === "gradient" ? "Gradient step" : "Random step";
  return `${step}: AugReg-B/16 falls from ${f.top1.augreg.clean}% to ${f.top1.augreg[cond]}% and SAM-B/16 from ${f.top1.sam.clean}% to ${f.top1.sam[cond]}%, drops of ${f.drop.augreg[cond]} and ${f.drop.sam[cond]} points, a gap of ${f.gap[cond]} points.`;
}

function render(data: Study): void {
  const f = data.figures;
  const saved = data.cases[0];
  const prefs = readPrefs(PREFS_KEY, { condition: "gradient" as Condition, file: saved.file });
  let condition: Condition = CONDITIONS.includes(prefs.condition) ? prefs.condition : "gradient";
  let current: Case = data.cases.find((c) => c.file === prefs.file) ?? saved;

  app.innerHTML = `
  <header class="hero">
    <div class="hero-text">
      <p class="eyebrow">A replication and extension of an ICLR paper on vision transformers and SAM</p>
      <h1>Does the flatter minimum that SAM finds keep a ViT accurate when its weights are pushed?</h1>
      <p class="paper-line">The paper's Section 5 table gives an augmented ViT-B/16 a dominant Hessian eigenvalue of 1659.3 and the SAM one 20.9, yet a similar training loss under Gaussian weight noise, 1.23 against 0.96.</p>
      <p class="finding">On ${f.images} held-out ImageNet-V2 images, one step along each model's own loss gradient cut AugReg-B/16 by ${f.drop.augreg.gradient} points of top-1 and SAM-B/16 by ${f.drop.sam.gradient}. The gap is <strong class="key">${f.gap.gradient} points</strong> (95% interval 44.3 to 51.5).</p>
      <p class="verdict">Filed as inconclusive: the interval's half-width is 3.6 points, wider than the 3.5-point precision floor set before the run. The sealed decision rule alone returns supported.</p>
      <p class="control">Control, same images: a random step gives a gap of ${f.gap.random} points (95% interval 20.3 to 27.0).</p>
      <p><a class="action" href="#bench">Inspect every image on the load bench</a></p>
    </div>
    <aside class="sheet saved" aria-labelledby="saved-title">
      <p class="sheet-label">Saved case, the first held-out image where the gradient step broke AugReg-B/16 and SAM-B/16 held</p>
      ${recordSheet(data, saved, "h2", "saved")}
      ${legend()}
    </aside>
  </header>

  <section class="halves" aria-label="The paper and our study">
    <article class="half" aria-labelledby="paper-title">
      <h2 id="paper-title">The paper</h2>
      <h3>What it set out to do</h3>
      <p>Chen, Hsieh and Gong report that vision transformers trained from scratch on ImageNet with basic Inception-style preprocessing converge at very sharp minima, and that the sharpness-aware minimizer (SAM) smooths those minima, raising clean accuracy and robustness with no large-scale pre-training and no strong augmentation.</p>
      <h3>Its method in plain terms</h3>
      <p>SAM takes each training step from the point of highest loss within a small radius of the current weights, so training favours weights whose whole neighbourhood has low loss.</p>
      <h3>What we replicated: the released SAM checkpoints against Table 2, on development images</h3>
      <h4>ImageNet-V2, 500 development images</h4>
      ${claimBlock(data, "C12")}
      ${claimBlock(data, "C14")}
      <h4>ImageNet-R, 1,000 development images</h4>
      ${claimBlock(data, "C13")}
      ${claimBlock(data, "C15")}
      <p class="note">Baseline verdict: pass. The extension started only after it. The vanilla and augmented checkpoints were never released, so the paper's SAM gains and its Section 5 table are not recomputed here.</p>
    </article>
    <article class="half" aria-labelledby="ours-title">
      <h2 id="ours-title">Our study</h2>
      <h3>Where it starts: the paper's Section 5 table</h3>
      ${claimBlock(data, "C1")}
      <h3>Gradient step, ${f.images} held-out ImageNet-V2 images</h3>
      ${claimBlock(data, "C2")}
      ${claimBlock(data, "C3")}
      ${claimBlock(data, "C4")}
      <h3>Random step, the same ${f.images} images</h3>
      ${claimBlock(data, "C7")}
      <h3>Gradient gap minus random gap, the same ${f.images} images</h3>
      ${claimBlock(data, "C8")}
      <h3>Before any step: clean top-1 on the held-out ImageNet-V2 and ImageNet-R images</h3>
      ${claimBlock(data, "C11")}
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-title" tabindex="-1">
    <h2 id="bench-title">Load bench: every held-out image under each condition</h2>
    <p class="lede">What the application does: choose a condition and a saved case. The plates show all ${f.images} images for both models, the case sheet shows the chosen image's six outcomes, and the export writes that record with the data hash and claim ids, which the bundled checker accepts.</p>
    <div class="controls">
      <div class="switch" role="group" aria-label="Condition">
        ${CONDITIONS.map((c) => `<button type="button" data-condition="${c}" aria-pressed="false">${CONDITION_NAME[c]}</button>`).join("")}
      </div>
      <div class="play">
        <button type="button" id="play">Play the three conditions</button>
        <span id="playstate" class="meta" aria-live="polite">stopped</span>
      </div>
    </div>
    <figure class="plates">
      ${MODELS.map((m) => `<div class="plate"><p class="plate-name">${MODEL_NAME[m]}</p><svg id="plate-${m}" viewBox="0 0 ${COLS * CELL} ${(data.images.length / COLS) * CELL}" role="img" aria-labelledby="plate-caption"></svg></div>`).join("")}
      <figcaption id="plate-caption" aria-live="polite"></figcaption>
    </figure>
    ${legend()}
    <div class="bench-grid">
      <div class="cases">
        <h3 id="cases-title">Saved cases</h3>
        <p class="meta">One image per gradient-step outcome pattern that occurs: the first such image in the sealed evaluation order.</p>
        <div class="case-list" role="group" aria-labelledby="cases-title">
          ${data.cases.map((c) => `<button type="button" data-case="${c.file}" aria-pressed="false"><span class="case-word">${esc(c.word)}</span><span class="case-pattern">AugReg ${c.augreg}, SAM ${c.sam}</span></button>`).join("")}
        </div>
      </div>
      <div class="sheet" id="case" aria-live="polite"></div>
    </div>
    <div class="export">
      <button type="button" id="export">Export this case record</button>
      <p id="export-status" class="meta" role="status"></p>
    </div>
  </section>

  <section class="more" aria-label="Details">
    <details>
      <summary>Methods and limits</summary>
      <div class="detail-body">
        <h3>Gradient step, calibration on 100 development images</h3>
        ${claimBlock(data, "C9")}
        <h3>Random step, calibration on the same development images</h3>
        ${claimBlock(data, "C10")}
        <h3>Precision of the gradient-step gap</h3>
        ${claimBlock(data, "C5")}
        ${claimBlock(data, "C6")}
        <h3>The control checkpoint and the directions</h3>
        ${claimBlock(data, "C18")}
        ${claimBlock(data, "C19")}
        <p>ImageNet-V2 matched-frequency is an assumption, because Table 2 does not name the set. Preprocessing is timm's default, because the paper's evaluation crop is not stated in the pages read. Novelty was not searched.</p>
      </div>
    </details>
    <details>
      <summary>Evidence and checks</summary>
      <div class="detail-body">
        <h3>Separate validation of the gradient-step and random-step results</h3>
        ${claimBlock(data, "C16")}
        <h3>Clean rerun of the extension</h3>
        ${claimBlock(data, "C17")}
        <p class="meta">Data file sha256 <code class="hash">${data.data_sha256}</code>, package version ${esc(data.package_version)}.</p>
      </div>
    </details>
    <details>
      <summary>Not run</summary>
      <div class="detail-body">${claimBlock(data, "C20")}</div>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <div class="detail-body">
        <ul class="sources">
          <li>The paper: Chen, Hsieh and Gong, ICLR, <a href="https://arxiv.org/abs/2106.01548v3">arXiv 2106.01548v3</a>, under the arXiv non-exclusive distribution license.</li>
          <li>SAM checkpoints: <a href="https://huggingface.co/timm/vit_base_patch16_224.sam_in1k">timm/vit_base_patch16_224.sam_in1k</a> and <a href="https://huggingface.co/timm/vit_base_patch32_224.sam_in1k">timm/vit_base_patch32_224.sam_in1k</a>, Apache-2.0.</li>
          <li>Control checkpoint: <a href="https://huggingface.co/timm/vit_base_patch16_224.augreg_in1k">timm/vit_base_patch16_224.augreg_in1k</a>, Apache-2.0.</li>
          <li>Data: <a href="https://github.com/modestyachts/ImageNetV2">ImageNetV2</a> (Recht et al.) and <a href="https://github.com/hendrycks/imagenet-r">ImageNet-R</a> (Hendrycks et al.), MIT. No image is copied to this site; cases are named by file id and class.</li>
          <li>Class words: timm's ImageNet synset and lemma lists, Apache-2.0. Design reference: Unslop by Damir Sokolovsky, CC BY 4.0.</li>
        </ul>
      </div>
    </details>
  </section>`;

  const plates = Object.fromEntries(MODELS.map((m) => [m, app.querySelector<SVGSVGElement>(`#plate-${m}`)!])) as Record<Model, SVGSVGElement>;
  const caption = app.querySelector<HTMLElement>("#plate-caption")!;
  const caseBox = app.querySelector<HTMLElement>("#case")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;

  const ring = (i: number) => `<rect class="p-ring" x="${(i % COLS) * CELL - 0.5}" y="${Math.floor(i / COLS) * CELL - 0.5}" width="${CELL + 1}" height="${CELL + 1}"/>`;
  const draw = () => {
    for (const m of MODELS) plates[m].innerHTML = platePaths(data, m, condition) + ring(current.index);
    caption.textContent = plateCaption(f, condition);
    app.querySelectorAll<HTMLButtonElement>("[data-condition]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.condition === condition)));
    app.querySelectorAll<HTMLButtonElement>("[data-case]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.case === current.file)));
    caseBox.innerHTML = recordSheet(data, current, "h3", "case");
    writePrefs(PREFS_KEY, { condition, file: current.file });
  };

  const playback = new Playback(CONDITIONS.length, 1600, (i) => { condition = CONDITIONS[i]; draw(); }, (s) => {
    playState.textContent = s;
    playBtn.textContent = s === "playing" ? "Pause" : "Play the three conditions";
  });
  playBtn.hidden = reducedMotion.matches;
  reducedMotion.addEventListener("change", () => { playBtn.hidden = reducedMotion.matches; if (reducedMotion.matches) playback.pause(); });
  playBtn.addEventListener("click", () => {
    if (playBtn.textContent === "Pause") { playback.pause(); return; }
    playback.reset();
    playback.play();
  });
  app.querySelectorAll<HTMLButtonElement>("[data-condition]").forEach((b) => b.addEventListener("click", () => {
    playback.pause();
    condition = b.dataset.condition as Condition;
    draw();
  }));
  app.querySelectorAll<HTMLButtonElement>("[data-case]").forEach((b) => b.addEventListener("click", () => {
    current = data.cases.find((c) => c.file === b.dataset.case) ?? current;
    draw();
  }));
  app.querySelector("#export")!.addEventListener("click", () => {
    const outcomes = Object.fromEntries(MODELS.map((m) => [m, Object.fromEntries(CONDITIONS.map((c) => [c, Number(data.per_image[m][c][current.index])]))]));
    const name = `vit-sam-step-case-${shortId(current.file)}.json`;
    downloadJson(name, { kind: "case-record", condition, cases: [{ file: current.file, word: current.word, outcomes }], plate_caption: plateCaption(f, condition) }, data, ["C2", "C3", "C7", "C16"]);
    app.querySelector<HTMLElement>("#export-status")!.textContent = `Saved ${name}`;
  });
  draw();
}

function legend(): string {
  return `<ul class="legend" aria-label="Tile key">
    <li>${tileSvg("right", "ink tile")}<span>right under the condition shown</span></li>
    <li>${tileSvg("broken", "rust tile with a cut")}<span>right before the step, broken by it</span></li>
    <li>${tileSvg("wrong", "hollow tile")}<span>wrong before the step</span></li>
  </ul>`;
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Study;
    if (!data.per_image || !Array.isArray(data.cases) || !data.cases.length || !data.figures) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
