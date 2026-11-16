# Agent brief - shared by every fan-out page of learn-metadata-catalog-lineage-with-phoebe

You are writing ONE static HTML session page. No servers, no npm. **If your target file already
exists on disk, do not write it; report that and stop.** Write the file, return its path and one
line of coverage. No HTML in your reply.

## Read first, in this order

1. The template page for YOUR track. Copy its structure, classes, SVG grammar and quiz markup
   EXACTLY, including how many options each question has:
   - Single track: `/Users/phoebe.fu/Documents/claude_work/github_repo/learn-metadata-catalog-lineage-with-phoebe/courses/01-why-nobody-trusts-the-numbers.html` (template; copy its
     structure, quiz markup with FOUR options per question, SVG grammar). Also skim
     `/Users/phoebe.fu/Documents/claude_work/github_repo/learn-metadata-catalog-lineage-with-phoebe/courses/04-the-blast-radius-bench.html` for rhythm and the bench numbers in use.
2. The source map: every verified number, its evidence tier, per-session coverage, the seams. Use
   ONLY its numbers; never invent a statistic; if a fact is missing, teach the uncertainty.
   `/Users/phoebe.fu/Documents/claude_work/github_repo/learn-metadata-catalog-lineage-with-phoebe/materials/official-course-map.md`
3. The stylesheet `:root` block for the palette tokens: `/Users/phoebe.fu/Documents/claude_work/github_repo/learn-metadata-catalog-lineage-with-phoebe/assets/style.css`
<!-- Slimming these reads (map block only, no stylesheet) is plan step 6: adopt only after an A/B
     page passes the same gate. docs/plans/2026-09-25-course-builder-token-diet.md -->

## Page skeleton (keep every component)

toolbar (crumb EXACTLY "Session N of 6", #toggle-all, #zoom-toggle) · masthead (eyebrow
"Learn Metadata, Catalog &amp; Lineage with Phoebe · Session N of 6", h1 with one `<span class="accent">`, .sub, .chip-row with the level chip
(s2 "🟢 Foundations", s3 "🟡 Core", s5 "🟠 Applied", s6 "🔴 Capstone"), then exactly the two audience chips of the template ("Data leads and governance owners", "Data and analytics engineers") and the time chip "45 min", .agenda a1-a4) · main.wrap · section#intro (Part 0: kicker, .lede, .legend pills,
.callout.win "★ What you walk out with tonight") · 3 Parts, each `section.section#part-N` with
section-kicker (klabel "Part N · covers ...", h2, `.tag.concept "N min live"`), a `.lede`, ONE
figure, `details.card` accordions (summary: `.mode.live` or `.mode.self`, title, `.mini`,
`.caret ▶`), at least one `.callout.example` with `span.ex-pill` "Real world" on the page ·
section#demo-1 Build-along (kicker `.tag.demo "★ 22 min · everyone builds"`, .lede, ONE figure,
`.steps > .step`, each with a `.prompt-box.good` carrying a `span.label`; 4 to 6 steps on the Constructed Ferngrove example, no install needed; the artifact named in your outline is the output of the last step)
· section#exercise Homework (ol, 4 items) · section#quiz (3 x `.quiz-q data-answer="0-based"`,
`p.qtext`, `button.qopt` "A · ..." as in your template, `p.qwhy`; one `p.quiz-score` after the
last) · section#official, h2 EXACTLY "What this session teaches, and where it came from",
`.covered > .covered-row` (pill solid ✓ / light ◐ + name + note), then the `.mono` line EXACTLY
"Every fact on this page, and its verification tier, is recorded in the course's source map." ·
section.cheat#cheatsheet (h3 "Session N cheat sheet <span>· pin this</span>", .grid-2 of six
.cheat-item) · `.callout.next` with `.nx-pill` "Next session" · footer.pagefoot · 
`<script src="../assets/app.js?v=1">`.

Head: the template's social meta block with this page's own title/description/url;
`<title>Session N · &lt;title&gt; - learn metadata, catalog and lineage with phoebe</title>`; `<link rel="stylesheet" href="../assets/style.css?v=1">`.
Nothing else external.

First `details.card` in the FIRST Part is `open`; no other. Sentence case headings. Warm
practitioner voice, concrete, never dry. Inside prompt-boxes escape `&` `<` `>`. 450 to 650 lines
is guidance about depth, never a target: never collapse whitespace, dissolve a list into a
paragraph, or drop a component to fit.

## Hard rules (a violation is rework)

- NEVER an em dash or en dash, anywhere (prose, code, aria-labels, comments). Hyphen only.
- No meta text: never "this course", "in this course", "the course teaches", "banned here". State
  the professional norm directly with its reason. The two exact estate phrases above are the only
  self-references; "session 5" cross-references are fine.
- Attribution "by Phoebe Fu". Never "built with" a tool.
- Every number comes from the map or is labelled constructed. For constructed data print "your
  numbers will differ", never invented outputs as if run.
- Contested or missing evidence: teach the disagreement; never resolve what the literature has not.
- Citations in the exact form of the map's appendix; anything marked secondary is "reported".
- NEVER "lottery" or "lotteries"; say the mechanism ("decided by row order", "arbitrary", "a
  random draw"). A verbatim quoted title in curly quotes is the only exception.
- Default to the English word. A Chinese term that is genuinely a name carries its English in
  brackets right after it, every occurrence: `店播 (brand rooms)`.
- Titles, widget ids and class names must not collide with siblings: never use the sibling headings "Lineage and blast radius", "The metadata layer: catalog, glossary, lineage", "Draw your ownership map", "Know your data", "Who owns this"; never the case names Pellmoor, Quarrybank, Harborlight, Halyard, Brightwater, Lumina, Marina, Himalaya, Fernhollow, Beacon, Tidewell, Larkfield, Callwell, Saltbox, Northwick, Cadence, Kettle & Co, Marchmont, Pulse, Parcelpoint; figure prefixes s2a.., s3a.., s5a.., s6a.. only; never define new CSS classes (use only classes that exist in style.css and the template); the bench classes mcl-* and the widget are only embedded with `<div class="mcl-bench" data-rung="rN"></div>` plus the two bench script tags (see course-specific rules).
- The running case is ALWAYS labelled "Constructed Ferngrove example" where it appears (a `.callout.example` with `span.ex-pill` "Constructed Ferngrove example" in Part 0 at least). Never Phoebe's employers, clients or projects. Never a ranking of commercial catalog vendors.
- Every Ferngrove bench number you quote must appear in the course map's CANON or secondary tables, character for character (e.g. "39 truly hit", "64%", "19 false alarms"). Do not compute new bench numbers. If your page embeds the bench (optional, only s6), add BEFORE app.js: `<script src="../assets/mcl-sample.js?v=1"></script>` and `<script src="../assets/mcl-live.js?v=1"></script>`.
- Tool facts (OpenLineage, OpenMetadata, DataHub, dbt, Marquez) only from the map's verified facts, with the tier the map gives; vendor claims are said to be vendor claims. Versions are "as read on 2026-11-16, re-check before relying on them".
- Seams: link siblings with the absolute URLs in Cross-links, never reteach what they own.
- No cross marks (no ✗ glyph anywhere); headings like "Without" / "With" instead. Never dark backgrounds or dark fills behind body text.
- Inside `.prompt-box` text escape `<` `>` `&` as entities (write `-&gt;`, never a raw `->`).

## Figure grammar (hand-drawn, every figure)

Palette, ONLY these hexes (no invented greys): `#540A40` (accent) `#3A062C` (accent deep, text on light) `#7A1C5E` (mid) `#DDB8D2` (soft) `#F8EEF4` (accent-50 tint fill) `#24121E` (ink) `#5E4A58` (muted text) `#D6C8D1` (faint lines) `#EDE4EA` (hairline) `#F2D58A` (manila contrast FILL, never text) `#6A4A00` (contrast-ink text) `#FCF4DE` (manila tint) · `#FFFFFF` · universal reds
`#991B1B` `#FEF2F2` `#FCA5A5` only for a wrong-way panel.

- `<figure class="zoomable">` > `<svg viewBox="0 0 880 H" role="img" aria-label="the data, not the
  shape">` > `<defs>` + `<style>` + content, then `<figcaption>🔍 Click to zoom - takeaway</figcaption>`.
  Grow H, never W.
- Prefix unique per figure, used for every class and id: s<session><letter>, e.g. s2a, s2b, s2c, s2d (filter id s2aSk, hachure s2aHc, arrow s2aAr, classes .s2aH etc.).
- `<defs>` holds three things with the figure prefix P: a wobble filter `id="PSk"` (`feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="<int>"` + `feDisplacementMap scale="2.4" xChannelSelector="R" yChannelSelector="G"`, `x="-3%" y="-3%" width="106%" height="106%"`), a hachure pattern `id="PHc"` (7x7 userSpaceOnUse, rotate(-38), one accent line, opacity .5), an open arrowhead `id="PAr"` (path `M1 1 L9 5 L1 9`, fill none, ink stroke 1.6). ALL shapes sit inside ONE `<g filter="url(#PSk)" fill="none" stroke="<ink>" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">`; rects carry a tiny rotation (-4 to 4 degrees for hand-placed items, under 1 for panels). Fills: white, accent-50, the hachure for "the pile" or "the data", and the contrast colour ONLY for the one thing the figure is about. One doodle anchor per figure, simple strokes, never a mascot. Text classes: `.PH` 800 12px ink heading · `.PL` 600 12px ink label · `.PS` 400 11px muted · `.PB` 800 11px contrast-ink · `.PV` 800 16-20px accent-deep value · `.PW` 800 12px white on a fill · `.PA` 700 11px accent axis caption · `.PN` 400 12px muted note. Hand-stacked items must not overlap as painted rects (the gate flags a pile).
- ALL `<text>` outside any filtered group, sans stack, never below 10.5px.
- Fit (owner: `diagram-kit.md`, change it there first): max chars ≈ (box width - 20) / 7 at 12px,
  6.4px/char at 11px; full-width note under 110 chars; 40px between neighbouring point labels; bottom
  note 22px below the last row, H clears it by 8px. When in doubt, shorten.
- Floor: one figure per Part plus one in the build-along. Draw the MECHANISM (who signs which glossary state; an OpenLineage START/COMPLETE event pair and the column facet mapping; the ingestion -> store -> search -> API flow of each tool; a usage funnel from search to answered question),
  never a metaphor literally, never decoration.

## Voice and honesty

Every Part gets a real-world story from the map's cases. Constructed cases say "constructed" on the
page: Ferngrove Market (constructed grocery chain), its owners, glossary, graph, weights and scores. DMBOK types are "reported" (study material, book not read). Adoption statistics: none have a stated method; never quote the "30%" or "40%" figures. DataHub certification was not researched: do not claim one. OpenMetadata Gold/Silver/Bronze certification is documented on Collate (managed) docs only: say so. Release versions: OpenMetadata 2.0.8 and DataHub v1.9.0 as read 2026-11-16 (year inferred from the read date).

## Cross-links (absolute URLs)

- Data Governance s3 Know your data: https://phoebefu6.github.io/learn-data-governance-with-phoebe/courses/03-know-your-data.html
- Governance 101 s5 Who owns this (DPO roles; s2 recap card links here): https://phoebefu6.github.io/learn-governance-101-with-phoebe/courses/a5-dpo-roles.html
- Data Observability builder s7 Lineage and blast radius (lineage during an incident; s3 links): https://phoebefu6.github.io/learn-data-observability-with-phoebe/courses/b7-lineage-blast-radius.html
- Incident Response responder s2 What read the bad data: https://phoebefu6.github.io/learn-data-incident-response-with-phoebe/courses/b2-what-read-the-bad-data.html
- Analytics Engineering builder s4 ref() and the DAG (s3 links): https://phoebefu6.github.io/learn-analytics-engineering-with-phoebe/courses/b4-ref-and-the-dag.html
- Analytics Engineering builder s9 Contracts, docs and deployment (s6 links): https://phoebefu6.github.io/learn-analytics-engineering-with-phoebe/courses/b9-contracts-docs-ci.html
- Data Pipelines s1 Follow the order (s3 links): https://phoebefu6.github.io/learn-data-pipelines-with-phoebe/courses/01-follow-the-order.html
- Hub: https://phoebefu6.github.io/learn-with-phoebe/

## Footer chain(s) and session titles

Chain: 01-why-nobody-trusts-the-numbers.html -> 02-owners-stewards-and-a-glossary.html -> 03-lineage-the-graph-behind-the-dashboard.html -> 04-the-blast-radius-bench.html -> 05-openmetadata-vs-datahub.html -> 06-the-first-place-people-look.html (last page: "← Prev" and "Course home" linking ../index.html).
Footer left: "Session N of 6 · learn-metadata-catalog-lineage-with-phoebe · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a>"
Footer right: "← Prev: <title>" and "Next: <title> →" (last page: "← Prev" and "Course home").

Session titles (exact, sentence case, one accent span in h1): 
1 Why nobody <span class="accent">trusts the numbers</span>
2 Owners, stewards and a glossary <span class="accent">people use</span>
3 Lineage: the graph <span class="accent">behind every dashboard</span>
4 The bench: <span class="accent">blast radius</span> before the change
5 Open tools: OpenMetadata vs DataHub, and <span class="accent">when to buy</span>
6 Adoption: the <span class="accent">first place</span> people look
(Footer/prev-next and <title> use the plain text, e.g. "Owners, stewards and a glossary people use".)
