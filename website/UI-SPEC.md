# UI spec: the step test site

## Audience and job

Readers who know vision transformers and sharpness-aware minimization (SAM), and a professor who reads the first screen only. The page has one job: show what happens to two ViT-B/16 checkpoints, one trained with SAM and one with augmentation and regularization (AugReg), when their weights get the same push. First the step along the loss gradient, then a random step, scored on the same 1,000 held-out ImageNet-V2 images. It must also say plainly what the paper showed, what we replicated from its released checkpoints, and why the result is filed as inconclusive.

## Direction

- Product: a one-page record of a weight-push test on two released ViT-B/16 checkpoints, for vision researchers.
- Character: exact, loaded, plain.
- World: a materials test bench. A sample takes a fixed load and either holds or yields, and the test sheet records each piece. Here the sample is a trained network, the load is a step of 0.02 times each weight tensor's norm, and each piece is one held-out image.
- Moment: the two survival plates (below). They carry the only rich color on the page.
- Signature: survival plates. Each of the 1,000 held-out images is one square tile, inked while the model still names it, rust where the step broke it, hollow where the model was already wrong before the step. The tile is a square because ViT-B/16 reads an image as square 16 by 16 pixel patches.

## Type pairing

System stacks only, no font downloads.
- Headings: Rockwell (slab serif, the face of test sheets and stamped plates), fallback Roboto Slab, Georgia, serif. Weight 400; size carries the hierarchy.
- Text and controls: Lucida Grande, fallback Lucida Sans Unicode, system-ui, sans-serif. Weights 400 and 500 (600 only for the case title).
- Figures and file ids: Menlo, fallback ui-monospace, monospace, with tabular figures.
- Scale, 1.25 ratio from 16px: 13, 14, 16, 20, 25, 32, 40. The h1 is 40px on desktop and 32px under 40rem. Body line height 1.6, headings 1.15.

## Palette

A steel-grey neutral ramp, so the surfaces read as a bench, not as paper; the accent is oxidised steel, used only for loss.

| Role | Light | Dark | Use |
| --- | --- | --- | --- |
| page | #f3f4f5 | #15181b | background |
| raised | #ffffff | #1d2125 | case sheet, plates |
| text | #1d2228 | #e6e9ec | primary text |
| text 2 | #444c55 | #bcc3ca | secondary text |
| muted | #59626c | #9ba4ad | captions, meta |
| held tile | #3f5568 | #a8b9c9 | image still right after the step |
| rust (accent) | #815e56 | #c99d92 | image broken by the step; the one key figure |
| hollow tile line | #7d8790 | #737d87 | image already wrong before the step |
| hairline | #d3d8dc | #343a40 | borders, decorative only |

Every text and line pair, light and dark, is in palette.json and checked by `prt contrast`: body text at 4.5:1 or more, tile fills and outlines and the focus ring at 3:1 or more against the plate surface.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Section gap 48 (32 on phones), card padding 24 (16 on phones), gap inside a group 8 to 12. Heading margin above is larger than below (48 and 12). Reading measure capped at 70ch.

## Layout archetype

Test sheet split. The first screen puts the question, the paper's result, our finding with its denominator, the random-step control and one action on the left. On the right sits one saved image's load record: its class, its file id and six tiles (two models, before the step, after the gradient step, after the random step). Below it, the paper half beside our half, each under headings that name their own setting. Then one load bench: the two 1,000-tile plates (the one measured chart), a condition switch, a short case list, the case evidence sheet, a finite three-frame playback and the export. Closed disclosures at the end: methods and limits, evidence, not run, sources and licenses. Single column under 56rem.

## Signature visualisation

The survival plates are drawn from the per-image correctness arrays in the validated run output, one SVG per model, 40 by 25 tiles. Held, broken and hollow tiles are three paths per plate, so the DOM stays small. The selected case gets a dark ring on both plates at the same position. The caption states each plate's share with numbers from claims.json only, so the picture never shows a figure the claims do not back.

## Control states

- Condition switch (before the step, gradient step, random step): three buttons with aria-pressed; the pressed one is filled with the text colour, the others outlined. Hover is a surface step, inside a hover media query only.
- Case list: buttons with aria-pressed and the class name as the label; the selected one carries a 3px rust bar on the start edge.
- Play: "Play the three conditions" becomes "Pause" while playing; the state line reads playing, paused or done. Hidden under reduced motion, where the switch does the same job.
- Export: one button; a status line confirms the file name after download.
- Every control is at least 44px tall with a visible 3px focus ring in the text colour. Loading shows a status line with aria-busy; a failed load shows the reason and a Retry button.

## Motion

One user-started playback: three frames (before, gradient, random) at 1.6 s each, then it stops. It pauses when the tab is hidden and is skipped under reduced motion. Tile colour changes cross-fade in 160 ms ease-out; nothing moves on load or scroll.

## Copy tone

Plain declaratives with denominators. Sentence case, no exclamation marks, no hype, no uppercase labels, no em or en dashes. Each claim sits under a heading that names its own setting. Every number comes from claims.json display values or the structural allow list. The inconclusive label sits next to the 47.9-point gap, never apart from it.

## References used

1. Unslop, signs.md and the nine passes (Damir Sokolovsky, CC BY 4.0, commit 620163e): one accent used for one meaning, weights 400 and 500, no uppercase tracked labels, no glow or gradient, quiet chrome around one rich moment (the plates).
2. The local /ui skill, design thinking, type and spacing scale and self-check: the 1.25 type scale, the 4px spacing steps, the muted non-purple palette rule, focus and hover rules, and the reduced-motion and 200% text checks.
3. The paper's Section 5 table and Table 2 (arXiv 2106.01548v3): the paper half shows the curvature and noise-loss numbers next to the reproduced Table 2 rows, so the worst case against average split is visible before our test.
4. ImageNetV2's class-folder layout and timm's ImageNet synset and lemma lists (Apache-2.0): case labels use the class word, never an invented name, and the file id is the image's own file name.
