(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))r(a);new MutationObserver(a=>{for(const i of a)if(i.type==="childList")for(const c of i.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&r(c)}).observe(document,{childList:!0,subtree:!0});function n(a){const i={};return a.integrity&&(i.integrity=a.integrity),a.referrerPolicy&&(i.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?i.credentials="include":a.crossOrigin==="anonymous"?i.credentials="omit":i.credentials="same-origin",i}function r(a){if(a.ep)return;a.ep=!0;const i=n(a);fetch(a.href,i)}})();async function D(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function V(e,t){try{const n=localStorage.getItem(e);if(!n)return t;const r=JSON.parse(n);return typeof r=="object"&&r!==null?{...t,...r}:t}catch{return t}}function G(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}function H(e,t,n,r){const a={schema:1,package_version:n.package_version,data_sha256:n.data_sha256,claim_ids:r,exported_at:new Date().toISOString(),...t},i=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(i),c.download=e,c.click(),URL.revokeObjectURL(c.href)}const w=window.matchMedia("(prefers-reduced-motion: reduce)");class U{constructor(t,n,r,a){this.steps=t,this.intervalMs=n,this.onStep=r,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(w.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}const L="vit-sam-step-prefs",S=["augreg","sam"],f=["clean","gradient","random"],x={augreg:"AugReg-B/16",sam:"SAM-B/16"},M={clean:"Before the step",gradient:"Gradient step",random:"Random step"},N={held:"right before the step and after it",broken:"right before the step, wrong after it",wrong:"wrong before the step and after it",fixed:"wrong before the step, right after it"},$=40,g=12,p=10,u=document.querySelector("#status"),O=document.querySelector("#error"),h=document.querySelector("#app"),v=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),j=e=>{let t=10;for(;t<e.length&&/^\d+$/.test(e.slice(0,t));)t+=2;return e.slice(0,t)};function o(e,t){const n=e.claims.find(r=>r.id===t);if(!n)throw new Error(`claim ${t} missing`);return`<p class="claim">${v(n.text)} <span class="tag">${n.id}, ${v(n.label)}</span></p>`}function _(e,t){const n=e==="wrong"?'<rect class="t-hollow" x="3" y="3" width="18" height="18"/>':`<rect class="${e==="broken"?"t-rust":"t-ink"}" x="2" y="2" width="20" height="20"/>${e==="broken"?'<path class="t-cut" d="M5 19 L19 5"/>':""}`;return`<svg class="tile" viewBox="0 0 24 24" width="24" height="24" role="img" aria-label="${v(t)}">${n}</svg>`}function q(e,t,n,r){const a=e.per_image[t].clean[r]==="1";return e.per_image[t][n][r]==="1"?"right":a&&n!=="clean"?"broken":"wrong"}function T(e,t,n,r){const a=S.map(i=>{const c=f.map(b=>{const d=q(e,i,b,t.index),l=d==="right"?"right":d==="broken"?"broken":"wrong";return`<td>${_(d,`${x[i]}, ${M[b]}: ${d==="broken"?"broken by the step":l}`)}<span class="cell-word">${l}</span></td>`}).join("");return`<tr><th scope="row">${x[i]}</th>${c}</tr>`}).join("");return`<${n} class="case-title" id="${r}-title">${v(t.word)}</${n}>
    <p class="meta">ImageNet-V2 file <code>${j(t.file)}</code>, one of the ${e.figures.images} held-out images</p>
    <div class="scroll-region" role="region" aria-label="${r==="saved"?"Saved case":"Selected case"} outcomes, ${v(t.word)}" tabindex="0">
      <table class="record"><thead><tr><th scope="col"><span class="visually-hidden">Model</span></th>${f.map(i=>`<th scope="col">${M[i]}</th>`).join("")}</tr></thead><tbody>${a}</tbody></table>
    </div>
    <p class="fates">Under the gradient step, AugReg-B/16 was ${N[t.augreg]}; SAM-B/16 was ${N[t.sam]}.</p>`}function z(e,t,n){let r="",a="",i="",c="";const b=e.images.length;for(let d=0;d<b;d++){const l=d%$*g+1,m=Math.floor(d/$)*g+1,C=q(e,t,n,d);C==="right"?r+=`M${l} ${m}h${p}v${p}h-${p}z`:C==="broken"?(a+=`M${l} ${m}h${p}v${p}h-${p}z`,i+=`M${l+2} ${m+p-2}L${l+p-2} ${m+2}`):c+=`M${l+1} ${m+1}h${p-2}v${p-2}h-${p-2}z`}return`<path class="p-ink" d="${r}"/><path class="p-rust" d="${a}"/><path class="p-cut" d="${i}"/><path class="p-hollow" d="${c}"/>`}function B(e,t){return t==="clean"?`Before the step: AugReg-B/16 names ${e.top1.augreg.clean}% of the ${e.images} images correctly and SAM-B/16 ${e.top1.sam.clean}%.`:`${t==="gradient"?"Gradient step":"Random step"}: AugReg-B/16 falls from ${e.top1.augreg.clean}% to ${e.top1.augreg[t]}% and SAM-B/16 from ${e.top1.sam.clean}% to ${e.top1.sam[t]}%, drops of ${e.drop.augreg[t]} and ${e.drop.sam[t]} points, a gap of ${e.gap[t]} points.`}function F(e){const t=e.figures,n=e.cases[0],r=V(L,{condition:"gradient",file:n.file});let a=f.includes(r.condition)?r.condition:"gradient",i=e.cases.find(s=>s.file===r.file)??n;h.innerHTML=`
  <header class="hero">
    <div class="hero-text">
      <p class="eyebrow">A replication and extension of an ICLR paper on vision transformers and SAM</p>
      <h1>Does the flatter minimum that SAM finds keep a ViT accurate when its weights are pushed?</h1>
      <p class="paper-line">The paper's Section 5 table gives an augmented ViT-B/16 a dominant Hessian eigenvalue of 1659.3 and the SAM one 20.9, yet a similar training loss under Gaussian weight noise, 1.23 against 0.96.</p>
      <p class="finding">On ${t.images} held-out ImageNet-V2 images, one step along each model's own loss gradient cut AugReg-B/16 by ${t.drop.augreg.gradient} points of top-1 and SAM-B/16 by ${t.drop.sam.gradient}. The gap is <strong class="key">${t.gap.gradient} points</strong> (95% interval 44.3 to 51.5).</p>
      <p class="verdict">Filed as inconclusive: the interval's half-width is 3.6 points, wider than the 3.5-point precision floor set before the run. The sealed decision rule alone returns supported.</p>
      <p class="control">Control, same images: a random step gives a gap of ${t.gap.random} points (95% interval 20.3 to 27.0).</p>
      <p><a class="action" href="#bench">Inspect every image on the load bench</a></p>
    </div>
    <aside class="sheet saved" aria-labelledby="saved-title">
      <p class="sheet-label">Saved case, the first held-out image where the gradient step broke AugReg-B/16 and SAM-B/16 held</p>
      ${T(e,n,"h2","saved")}
      ${R()}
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
      ${o(e,"C12")}
      ${o(e,"C14")}
      <h4>ImageNet-R, 1,000 development images</h4>
      ${o(e,"C13")}
      ${o(e,"C15")}
      <p class="note">Baseline verdict: pass. The extension started only after it. The vanilla and augmented checkpoints were never released, so the paper's SAM gains and its Section 5 table are not recomputed here.</p>
    </article>
    <article class="half" aria-labelledby="ours-title">
      <h2 id="ours-title">Our study</h2>
      <h3>Where it starts: the paper's Section 5 table</h3>
      ${o(e,"C1")}
      <h3>Gradient step, ${t.images} held-out ImageNet-V2 images</h3>
      ${o(e,"C2")}
      ${o(e,"C3")}
      ${o(e,"C4")}
      <h3>Random step, the same ${t.images} images</h3>
      ${o(e,"C7")}
      <h3>Gradient gap minus random gap, the same ${t.images} images</h3>
      ${o(e,"C8")}
      <h3>Before any step: clean top-1 on the held-out ImageNet-V2 and ImageNet-R images</h3>
      ${o(e,"C11")}
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-title" tabindex="-1">
    <h2 id="bench-title">Load bench: every held-out image under each condition</h2>
    <p class="lede">What the application does: choose a condition and a saved case. The plates show all ${t.images} images for both models, the case sheet shows the chosen image's six outcomes, and the export writes that record with the data hash and claim ids, which the bundled checker accepts.</p>
    <div class="controls">
      <div class="switch" role="group" aria-label="Condition">
        ${f.map(s=>`<button type="button" data-condition="${s}" aria-pressed="false">${M[s]}</button>`).join("")}
      </div>
      <div class="play">
        <button type="button" id="play">Play the three conditions</button>
        <span id="playstate" class="meta" aria-live="polite">stopped</span>
      </div>
    </div>
    <figure class="plates">
      ${S.map(s=>`<div class="plate"><p class="plate-name">${x[s]}</p><svg id="plate-${s}" viewBox="0 0 ${$*g} ${e.images.length/$*g}" role="img" aria-labelledby="plate-caption"></svg></div>`).join("")}
      <figcaption id="plate-caption" aria-live="polite"></figcaption>
    </figure>
    ${R()}
    <div class="bench-grid">
      <div class="cases">
        <h3 id="cases-title">Saved cases</h3>
        <p class="meta">One image per gradient-step outcome pattern that occurs: the first such image in the sealed evaluation order.</p>
        <div class="case-list" role="group" aria-labelledby="cases-title">
          ${e.cases.map(s=>`<button type="button" data-case="${s.file}" aria-pressed="false"><span class="case-word">${v(s.word)}</span><span class="case-pattern">AugReg ${s.augreg}, SAM ${s.sam}</span></button>`).join("")}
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
        ${o(e,"C9")}
        <h3>Random step, calibration on the same development images</h3>
        ${o(e,"C10")}
        <h3>Precision of the gradient-step gap</h3>
        ${o(e,"C5")}
        ${o(e,"C6")}
        <h3>The control checkpoint and the directions</h3>
        ${o(e,"C18")}
        ${o(e,"C19")}
        <p>ImageNet-V2 matched-frequency is an assumption, because Table 2 does not name the set. Preprocessing is timm's default, because the paper's evaluation crop is not stated in the pages read. Novelty was not searched.</p>
      </div>
    </details>
    <details>
      <summary>Evidence and checks</summary>
      <div class="detail-body">
        <h3>Separate validation of the gradient-step and random-step results</h3>
        ${o(e,"C16")}
        <h3>Clean rerun of the extension</h3>
        ${o(e,"C17")}
        <p class="meta">Data file sha256 <code class="hash">${e.data_sha256}</code>, package version ${v(e.package_version)}.</p>
      </div>
    </details>
    <details>
      <summary>Not run</summary>
      <div class="detail-body">${o(e,"C20")}</div>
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
  </section>`;const c=Object.fromEntries(S.map(s=>[s,h.querySelector(`#plate-${s}`)])),b=h.querySelector("#plate-caption"),d=h.querySelector("#case"),l=h.querySelector("#play"),m=h.querySelector("#playstate"),C=s=>`<rect class="p-ring" x="${s%$*g-.5}" y="${Math.floor(s/$)*g-.5}" width="${g+1}" height="${g+1}"/>`,k=()=>{for(const s of S)c[s].innerHTML=z(e,s,a)+C(i.index);b.textContent=B(t,a),h.querySelectorAll("[data-condition]").forEach(s=>s.setAttribute("aria-pressed",String(s.dataset.condition===a))),h.querySelectorAll("[data-case]").forEach(s=>s.setAttribute("aria-pressed",String(s.dataset.case===i.file))),d.innerHTML=T(e,i,"h3","case"),G(L,{condition:a,file:i.file})},y=new U(f.length,1600,s=>{a=f[s],k()},s=>{m.textContent=s,l.textContent=s==="playing"?"Pause":"Play the three conditions"});l.hidden=w.matches,w.addEventListener("change",()=>{l.hidden=w.matches,w.matches&&y.pause()}),l.addEventListener("click",()=>{if(l.textContent==="Pause"){y.pause();return}y.reset(),y.play()}),h.querySelectorAll("[data-condition]").forEach(s=>s.addEventListener("click",()=>{y.pause(),a=s.dataset.condition,k()})),h.querySelectorAll("[data-case]").forEach(s=>s.addEventListener("click",()=>{i=e.cases.find(A=>A.file===s.dataset.case)??i,k()})),h.querySelector("#export").addEventListener("click",()=>{const s=Object.fromEntries(S.map(E=>[E,Object.fromEntries(f.map(I=>[I,Number(e.per_image[E][I][i.index])]))])),A=`vit-sam-step-case-${j(i.file)}.json`;H(A,{kind:"case-record",condition:a,cases:[{file:i.file,word:i.word,outcomes:s}],plate_caption:B(t,a)},e,["C2","C3","C7","C16"]),h.querySelector("#export-status").textContent=`Saved ${A}`}),k()}function R(){return`<ul class="legend" aria-label="Tile key">
    <li>${_("right","ink tile")}<span>right under the condition shown</span></li>
    <li>${_("broken","rust tile with a cut")}<span>right before the step, broken by it</span></li>
    <li>${_("wrong","hollow tile")}<span>wrong before the step</span></li>
  </ul>`}async function P(){u.hidden=!1,u.setAttribute("aria-busy","true"),u.textContent="Loading saved results",O.hidden=!0;try{const e=await D();if(!e.per_image||!Array.isArray(e.cases)||!e.cases.length||!e.figures)throw new Error("unexpected data shape");F(e),h.hidden=!1,h.setAttribute("data-ready",""),u.setAttribute("aria-busy","false"),u.textContent="Saved results loaded",u.hidden=!0}catch{u.setAttribute("aria-busy","false"),u.textContent="",O.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{P()});P();
