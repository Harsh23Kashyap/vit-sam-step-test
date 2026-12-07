# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs.md checked group by group against three images from the QA runs: desktop-home.png from the first run, then phone-text-250.png and a crop of phone-text-250.png beside tablet-text-200.png (qa/enlarged-text-review.png) from the second run. The direction is in UI-SPEC.md.

## Audit

| Group | Sign found | Where | Fix |
| --- | --- | --- | --- |
| Surfaces and color | none: no gradients, glows, blobs or neon borders; one neutral steel ramp | whole page | none needed |
| Surfaces and color | the accent did two jobs: loss (rust tiles, the 47.9-point figure) and the verdict bar | hero | verdict bar moved to the text colour, so rust means loss only |
| Type | none: Rockwell at 400, text at 400 and 500, no uppercase labels, no italic emphasis | whole page | none needed |
| Type | hyphenation split the evidence tags ("actual lo-cal execution") | claim tags | hyphens off for tags |
| Icons | none: no emoji; the only marks are the three tile shapes, one size | legend, record, plates | none needed |
| Spacing | none found on the 4px scale; card padding 24, section gap 48 | whole page | none needed |
| Copy | none: no exclamation marks, greetings or hype; changes carry their reference ("from 65.3% to 8.5%") | whole page | none needed |
| Components | the six-cell case record was clipped at its right edge in the narrow hero column ("righ", "broken by the ste") | saved case sheet, desktop and tablet 200% | cell words shortened to right, broken and wrong, word set under the tile, row headers allowed to wrap |
| Components | one chart only (the two plates), two series by model, one highlight colour | load bench | none needed |
| Landing and hero | no pill badge, one action link, split layout rather than a centred stack | hero | none needed |
| Visuals | none: the plates are drawn from the per-image results, no stock or decorative image | load bench | none needed |
| Motion | none: one user-started three-frame playback, 160 ms colour fades, nothing moves on load | load bench | none needed |
| Motion | found later by the final verifier in two QA step screenshots: buttons faded their fill over 160 ms while the text colour switched at once, so the pressed and the released label each vanished for that time | condition switch, saved cases | button fade removed; fill, text and border now change in the same frame |

## Checklist after the fixes

- One bright element: the survival plates carry the colour; the hero sheet repeats their three tile marks at a larger size.
- Quiet chrome: buttons are outlined in the hollow-tile grey, pressed ones filled with the text colour, with no fade between the two states.
- The site reads as this study only: plates of 1,000 held-out images, a rust cut for each image a step broke.
- Accent, corrected by the verifier: rust also draws the start-edge bar of the selected saved case (site.css, `.case-list button[aria-pressed="true"]`), as UI-SPEC.md asks for the case list, so the audit row above that says "rust means loss only" leaves that bar out. The dark fill marks the selection on its own; the bar is a second cue.
- Enlarged text: phone at 250% and tablet at 200% read in one column with no sideways scroll (QA overflow and narrow-column checks pass); the clipped record table seen at 200% is the fix above.

## Not verified

- QA runs 3 and 4 (after the table fix, then after renaming three claim headings to name their settings) were checked by their reports only, 39 of 39 checks passing each time; their screenshots were not opened, because this stage allows three screenshot views.
- QA run 5, after the button fade was removed, passed 39 of 39 checks. Of its 13 screenshots, 4 were looked at: the two step shots (choose the random step, pick the tarantula case), where every button label shows, and the load bench band (pixel rows 1300 to 2500) of the light and dark desktop home shots, where all four bench buttons show their labels. The other 9 were judged from the report only.
- No screen-reader session and no test with people.
