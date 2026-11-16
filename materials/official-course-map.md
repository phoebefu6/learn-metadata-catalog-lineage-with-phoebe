# learn-metadata-catalog-lineage-with-phoebe - source map

Internal build document. Not linked from any audience-facing page.

Bucket `gov`, difficulty 2, audience both (data leads and governance owners; data and analytics
engineers who run the catalog and emit lineage), 6 sessions, single track, running case.
Built 2026-11-16. Sources read 2026-11-16. **Fast-moving: re-verify the OpenLineage spec version,
the OpenMetadata and DataHub release notes, and the dbt column-lineage plan gates before delivery.**

---

## The question the whole course answers

When someone asks "can I trust this number, and what breaks if I change it?", how fast does your
catalog answer? The catalog is a PRODUCT with users, not a compliance inventory.

## Running case: Constructed Ferngrove example (fictional, label it every time)

**Ferngrove Market**, a constructed regional grocery chain: POS, a loyalty app, a supplier feed,
e-commerce orders, a warehouse with about 400 tables and about 60 dashboards. Few tables have an
owner, "weekly sales" has three definitions, and a column rename last quarter broke the board pack.
Every page says "Constructed Ferngrove example" where the case appears. Never Phoebe's employers,
clients or projects.

The three "weekly sales" definitions (constructed, used on s1 and s2):

| Metric | Definition | Owner after the drive |
|---|---|---|
| Weekly sales (finance) | net of VAT, net of ecom refunds, store + ecom | Finance analytics |
| Weekly sales (ops) | gross incl. VAT, POS + ecom lines | Store Ops data |
| Weekly sales (ecom) | ecom orders placed, order_total incl. delivery fee | Ecom engineering |

The running artifact, **Ferngrove's catalog starter kit**, grows each session:
s1 ownership map -> s2 glossary -> s3 lineage graph -> s4 blast-radius report -> s5 tool decision
note -> s6 90-day adoption plan (the scored capstone).

## Sessions (final titles; h1 accent in brackets)

| # | File | Title | Diff |
|---|---|---|---|
| 1 | `courses/01-why-nobody-trusts-the-numbers.html` | Why nobody [trusts the numbers] | green |
| 2 | `courses/02-owners-stewards-and-a-glossary.html` | Owners, stewards and a glossary [people use] | green |
| 3 | `courses/03-lineage-the-graph-behind-the-dashboard.html` | Lineage: the graph [behind every dashboard] | yellow |
| 4 | `courses/04-the-blast-radius-bench.html` | The bench: [blast radius] before the change | orange |
| 5 | `courses/05-openmetadata-vs-datahub.html` | Open tools: OpenMetadata vs DataHub, and [when to buy] | orange |
| 6 | `courses/06-the-first-place-people-look.html` | Adoption: the [first place] people look | red |

---

## Seams with siblings (pick the side out loud, link with absolute https, never reteach)

| Sibling page | They own | This course owns |
|---|---|---|
| learn-data-governance s3 Know your data (https://phoebefu6.github.io/learn-data-governance-with-phoebe/courses/03-know-your-data.html) | inventory, mapping, classification for the law | the catalog as a product: owners, glossary, lineage, adoption. s1 links it. |
| learn-governance-101 a5 Who owns this (https://phoebefu6.github.io/learn-governance-101-with-phoebe/courses/a5-dpo-roles.html) | who owns what, DPO roles | one recap card on s2, link out |
| learn-data-observability b7 Lineage and blast radius (https://phoebefu6.github.io/learn-data-observability-with-phoebe/courses/b7-lineage-blast-radius.html) | lineage DURING an incident: why did it break, what did it reach | the graph itself, and blast radius BEFORE a change. s3 and s4 link it. |
| learn-data-incident-response b2 What read the bad data (https://phoebefu6.github.io/learn-data-incident-response-with-phoebe/courses/b2-what-read-the-bad-data.html) | responding to broken data | none; s4 links it for the incident flow |
| learn-analytics-engineering b4 ref() and the DAG (https://phoebefu6.github.io/learn-analytics-engineering-with-phoebe/courses/b4-ref-and-the-dag.html), b9 Contracts, docs and deployment (https://phoebefu6.github.io/learn-analytics-engineering-with-phoebe/courses/b9-contracts-docs-ci.html) | dbt models, tests, docs, exposures in depth | dbt as ONE lineage source; never teach dbt modelling. s3 links b4, s6 links b9. |
| learn-data-pipelines 01 Follow the order (https://phoebefu6.github.io/learn-data-pipelines-with-phoebe/courses/01-follow-the-order.html) | tracing one order to a dashboard (exec) | lineage at scale, column level, impact analysis. s3 links it. |
| learn-data-literacy | consuming numbers as an exec | none |

---

## Verified facts with evidence tiers

Tiers: **read** = page fetched and quote seen 2026-11-16; **reported** = secondary source or search
summary only; **vendor** = a vendor's own claim about itself, unverified.

### Metadata types (s1)
- DAMA-DMBOK2 ch. 12 Metadata Management splits metadata into business, technical and operational. **reported** (DMBOK-based study flashcards; the DAMA site does not state the types; DMBOK text not read). Teach it as "the DMBOK split, as commonly taught".
- Business metadata "focuses largely on the content and condition of the data"; technical metadata covers "the technical details of data, the systems that store data"; operational metadata "describes details of the processing and accessing of data". **reported** (brainscape DMBOK flashcards).
- DAMA: DMBOK 2.0 revised 2024; a DMBOK 3.0 project started in 2025 as an evergreening initiative. **read** (dama.org DMBOK page).

### OpenLineage (s3, s4)
- "OpenLineage is an open platform for collection and analysis of data lineage." **read** (openlineage.io).
- LF AI & Data Foundation Graduate project, Apache-2.0. **read** (GitHub README). Graduation date July 2023 **reported**.
- Docs site shows version 1.55.0; core JSON schema id is spec 2-0-2. **read**. Re-verify before delivery.
- Three core entities: "A Run is an instance of a Job that represents one of its occurrences in time." "A Job is a process that consumes or produces Datasets." "A Dataset is an abstract representation of data." **read** (docs/spec/object-model).
- Jobs and datasets are identified by a unique name within a namespace; the client maintains runId across the run's events. **read**.
- RunEvent carries eventType, eventTime, run.runId, job (namespace, name), inputs, outputs, producer, schemaURL. **read** (OpenLineage.json).
- eventType values START, RUNNING, COMPLETE, ABORT, FAIL, OTHER; "It is required to issue 1 START event and 1 of [ COMPLETE, ABORT, FAIL ] event per run." **read**.
- Facets extend all three entities; facet families job, run, dataset, input dataset, output dataset. **read**.
- Column lineage dataset facet (`columnLineage`, schema 1-2-0) "maps output fields into input fields used to evaluate them"; each input field has namespace, name, field, transformations; type DIRECT or INDIRECT; subtypes DIRECT: IDENTITY, TRANSFORMATION, AGGREGATION; INDIRECT: JOIN, GROUP_BY, FILTER, SORT, WINDOW, CONDITIONAL; a `masking` boolean. **read**.
- Naming: Postgres namespace `postgres://{host}:{port}`, name `{database}.{schema}.{table}`; BigQuery namespace `bigquery`, name `{project id}.{dataset name}.{table name}`; Airflow task job name `{dag_id}.{task_id}`. **read** (docs/spec/naming).
- Integrations listed: Airflow, Flink, Hive, Spark, dbt, Feast, Great Expectations, Presto, Trino. Airflow has an official provider `apache-airflow-providers-openlineage`. Spark uses `OpenLineageSparkListener`; "Column-level lineage for Spark is turned on by default". `dbt-ol` is "a 1:1 drop-in replacement for the standard dbt command" and reads dbt's JSON artifacts after the run. **read**.
- Marquez: "the reference implementation of OpenLineage"; collects dataset, job and run metadata; PostgreSQL 14; Apache-2.0. **read**.

### dbt as a lineage source (s3)
- `ref` lets dbt "automatically build the dependency graph"; `source()` "creates a dependency between the model and the source table". **read**.
- A ref hidden in an unevaluated branch is missed; the fix is a `-- depends_on: {{ ref(...) }}` SQL comment. **read**.
- Exposures "define and describe a downstream use of your dbt project"; required name, type (dashboard, notebook, analysis, ml, application), owner (name or email). **read**.
- Column-level lineage in dbt Catalog needs an Enterprise or Enterprise+ plan; locally it needs dbt v2 with strict static analysis. It "relies on SQL parsing", cannot parse Python models, and "doesn't reflect other usage like joins and filters". **read**. Re-verify plan gates before delivery.
- jaffle-shop (dbt-labs) has NO licence (GitHub API licence null). The Ferngrove graph is therefore fully constructed; nothing is copied from jaffle-shop. **read**.

### Parsed lineage limits (s3)
- DataHub's SQL parser is built on sqlglot and "generally only analyze[s] static table references" (dynamic SQL out of reach); `SELECT *` expansion depends on the schemas DataHub holds; UNNEST and multi-statement SQL are not supported for column lineage; no column-level lineage for `MERGE INTO`. **read**.
- DataHub claims "97-99% accuracy" for its parser, no method given. **vendor**. Teach as a vendor claim.

### OpenMetadata (s5)
- Metadata model defined as JSON Schemas; "Entities are stored as JSON documents in the database." **read**.
- Requires MySQL or PostgreSQL plus Elasticsearch or OpenSearch. **read**. Ingestion framework underpins all connectors; ingestion runs on Airflow **reported**.
- "130+ connectors". **vendor** (GitHub README).
- Lineage: table and column level, editable by hand in the UI; Usage and Lineage workflows parse query logs; view lineage from view definitions; dbt lineage from the manifest; an OpenLineage connector consumes events from Kafka or AWS Kinesis; a REST API accepts OpenLineage events. **read**.
- Glossary: "A Glossary is a Controlled Vocabulary"; with reviewers, a new term triggers an approval workflow and shows as Draft until a reviewer approves; with no reviewers terms are approved by default. **read**.
- Ownership: "either a team or multiple user can be the owner"; team ownership recommended "because individual users will only have part of the context". **read**.
- Tiers: Tier 1 most important to Tier 5; system classification tags. **read**. Gold/Silver/Bronze certification workflows documented on Collate's docs (managed OpenMetadata) **read**, not confirmed on the open-source docs.
- Domains (source-aligned, aggregate, consumer-aligned) and data products. **read**.
- Latest stable 2.0.8 (13 Nov 2026, year inferred), Apache 2.0, Collate is the managed service. **read**.

### DataHub (s5)
- Metadata model of entities and aspects; one metadata service (GMS) with REST and GraphQL APIs; document store in an RDBMS; a Metadata Change Log event over Kafka after each committed change; lineage queries go to a graph index. **read**.
- Ingestion supports "push, pull, asynchronous and synchronous models". **read**.
- Lineage: table and column level; manual add or remove of edges in the UI; accepts OpenLineage events on a REST endpoint. **read**.
- Ownership types built in: Technical Owner, Business Owner, Data Steward, None; custom types allowed. **read**.
- Glossary terms in term groups, with lifecycle stages Draft, In Review, Rejected, Published, Deprecated, Archived. **read**.
- Domains and data products ("managed by a specific domain team"). **read**.
- dbt ingestion source reads manifest.json (required) and catalog.json (optional) and "captures table- and column-level lineage". **read** (docs.datahub.com/docs/generated/ingestion/sources/dbt, added at verify).
- The Metadata Index Applier (mae-consumer-job) consumes the MCL stream "which applies the changes to the graph and search index accordingly". **read** (metadata-serving, added at verify).
- Latest v1.9.0 (16 Nov 2026, year inferred), Apache 2.0, originated at LinkedIn; Acryl Data rebranded as DataHub in May 2025; DataHub Cloud is the commercial tier. **read** (release page; press for the rebrand).
- DataHub certification feature: NOT researched; do not claim one.

### Managed and commercial catalogs, as a category (s5, no ranking)
- Collate (managed OpenMetadata), DataHub Cloud, Atlan, Collibra, Databricks Unity Catalog, Google Knowledge Catalog (formerly Dataplex Universal Catalog), AWS Glue Data Catalog. **read** (each vendor's own page; descriptions are vendor claims).
- Microsoft is consolidating Purview Unified Catalog governance into Microsoft Fabric; maintenance mode through 12 Nov 2027, no new accounts. **read** (learn.microsoft.com).

### Ownership models (s2, contested)
- Data mesh (Zhamak Dehghani, martinfowler.com, 3 Dec 2020): "domain-oriented decentralized data ownership and architecture"; responsibility goes "to people who are closest to the data"; federated computational governance is "led by the federation of domain data product owners and data platform product owners". **read**.
- Counterpoint: Subbu Allamaraju (19 Nov 2021) argues each principle needs major changes in technology, process and roles: "I don't believe that there is a straight road ahead". **read**.
- Recurring critiques (domains lack capacity, governance harder when decentralised) **reported**.
- Teach the disagreement: central ownership is consistent but a bottleneck; federated ownership scales but fragments definitions. Never resolve it.

### Adoption (s6)
- Dataedo (vendor blog, 21 Jul 2025): "A catalog is only as good as the confidence people have in it." "Success grows from use, not from volume." **vendor** (no statistics).
- Atlan (vendor): fit the catalog into existing tools plus training and follow-up. **vendor**, paraphrase only.
- "Fewer than 30% of users engage" and "40% fail for lack of adoption" figures circulate with no basis found. **NOT USED** on any page. Teach that adoption numbers in vendor posts rarely carry a method.

---

## The bench: lineage blast radius (s4), CANON

Engine `assets/mcl-live.js`, data `assets/mcl-sample.js` (24 KB), reference `materials/mcl_reference.py`,
node runner `materials/mcl-node.js`, comparison `materials/compare-ladder.py`.
**Python vs node: 269,299 values agree across 12,000 scenarios (every asset x whole table, first and
last column x 5 change types x 8 settings); a planted one-unit fault is caught (exit 1).**

Graph (Constructed Ferngrove example): **108 assets** (14 raw, 14 staging, 7 intermediate, 14 marts,
12 metrics, 5 ML, 6 exports, 2 notebooks, 34 dashboards), **149 edges** with column pairs on every
edge. Capture method per edge (SIMULATED assignment): parsed 106, emitted 20, manual 17, dark 6;
113 edges carry column detail when captured. Owners: 28 as found, 100 after the ownership drive
(8 orphans nobody claims). Certified: 4 as found, 20 after the certification drive.

Rules: TRUE impact = column-level walk over every edge, including dark ones. REPORTED = walk over
only edges whose method is in the coverage set; column level only where the capture carries column
detail (parsed SQL without SELECT * or dynamic SQL; emitted from Spark or Airflow; not Python model
code; never manual edges), table level otherwise. Freshness delay is a whole-table event: both walks run at table level for it (a late input delays every downstream job).
Joins are modelled as feeding the key column. Percent = integer, half rounds up.

### Canon change: rename `raw.pos_line_items.net_amount` (the POS upgrade that broke the board pack)

Truly hit: **39 assets, 20 dashboards, 14 consumer groups, 6 owners needed (after the drive)**.

| Rung | Settings | Reported | Missed | False alarms | Seen | Dashboards seen | Consumers warned | Owners notified | Unowned | Uncertified |
|---|---|---|---|---|---|---|---|---|---|---|
| r0 As found | no lineage, owners/cert as found | 0 | 39 | 0 | 0% | 0 of 20 | 0 of 14 | 0 (3 needed) | 79% | 97% |
| r1 Owners assigned | no lineage, owners after | 0 | 39 | 0 | 0% | 0 of 20 | 0 of 14 | 0 (6 needed) | 10% | 97% |
| r2 Parsed lineage | parsed, table level | 34 | 14 | 9 | 64% | 13 of 20 | 12 of 14 | 7 (6 needed) | 10% | 97% |
| r3 + emitted lineage | parsed+emitted, table level | 46 | 10 | 17 | 74% | 14 of 20 | 12 of 14 | 8 (6 needed) | 10% | 97% |
| r4 + column level | parsed+emitted, column | 29 | 10 | 0 | 74% | 14 of 20 | 12 of 14 | 6 (6 needed) | 10% | 97% |
| r5 Certified paths | +manual, column, cert after | 35 | 4 | 0 | 90% | 19 of 20 | 13 of 14 | 6 (6 needed) | 10% | 59% |
| t1 Trap: trust parsed only | parsed, column, cert after | 25 | 14 | 0 | 64% | 13 of 20 | 12 of 14 | 6 (6 needed) | 10% | 59% |
| t2 Trap: trust table level | +manual, table level, cert after | 54 | 4 | 19 | 90% | 19 of 20 | 13 of 14 | 8 (6 needed) | 10% | 59% |

Table-level fallback edges walked (column mode only): r4 5, r5 15, t1 5.
Missed at r2: finance_weekly_xlsx, store_manager_email, vat_extract, board_commentary, pricing_analysis,
board_pack, store_scorecard, pricing_watch, store_footfall, weekly_ops, new_stores, fct_promo_performance,
promo_roi, promo_review. Missed at r5 (dark, no tool and no person recorded them): vat_extract,
board_commentary (notebook), pricing_analysis (notebook), pricing_watch.

Reading the ladder (what pages may say):
- Owners alone change who you can call (unowned 79% -> 10%) but not what you can see (0 of 39).
- Parsed lineage shows 64% of the true blast radius and raises 9 false alarms at table level.
- Emitted lineage lifts seen to 74% but table level ALSO lifts false alarms to 17: more edges at table level means more noise.
- Column level removes every false alarm (46 -> 29 reported, 0 false) without losing a true hit.
- Certifying paths forces someone to write down the manual edges: the board pack becomes visible (19 of 20 dashboards). 4 assets stay invisible because nobody ever recorded them.
- Two traps, two directions: parsed-only UNDER-reports (14 missed); table-level-only OVER-reports (19 false alarms, 8 owners paged for 6 needed). Lineage coverage is what misses impact; table level is what cries wolf.

### Secondary scenarios (computed, same engine)

| Change | Setting | True | Reported | Missed | False | Seen |
|---|---|---|---|---|---|---|
| Delay whole table raw.supplier_deliveries (freshness, table grain) | r2 / t1 | 15 | 1 | 14 | 0 | 7% |
| same | r3 / r4 | 15 | 13 | 2 | 0 | 87% |
| same | r5 / t2 | 15 | 15 | 0 | 0 | 100% |
| Semantic change metric.weekly_sales_finance.value | r2 / r4 | 5 | 3 | 2 | 0 | 60% |
| same | r5 | 5 | 5 | 0 | 0 | 100% (uncertified 20%) |
| Rename stg.loyalty_members.tier | r2 | 4 | 0 | 4 | 0 | 0% |
| same | r4 | 4 | 3 | 1 | 0 | 75% |
| same | t2 | 4 | 18 | 0 | 14 | 100% |
| Drop raw.pos_transactions.customer_card | r2 | 15 | 34 | 5 | 24 | 67% |
| same | r4 | 15 | 14 | 1 | 0 | 93% |
| same | t2 | 15 | 54 | 0 | 39 | 100% |

The supplier-deliveries case is the emitted-lineage lesson: its downstream runs in Spark, so parsed
SQL sees 1 of 15. Freshness is a whole-table event: both walks run at table level for it, so T2 equals R5. The customer_card case is the column-level lesson: table level reports 34 for a
true 15.

---

## Per-session coverage

**s1 Why nobody trusts the numbers** (green). Parts: (1) the three metadata kinds (DMBOK split, reported) drawn on one Ferngrove table; (2) the catalog as the answer to "can I use this?": four questions a user asks (what is it, who owns it, where does it come from, is it fresh and certified); (3) the cost of the missing answer: Ferngrove's three weekly-sales numbers and last quarter's rename. Build-along: trace who owns weekly sales table by table through the constructed lineage (POS -> board pack), using the bench data on the page (r0 vs r1 numbers: owners found 3 of 6 needed). Artifact: ownership map. Links: data-governance s3.

**s2 Owners, stewards and a glossary people use** (green). Parts: (1) owner vs steward vs custodian (DataHub's Technical Owner / Business Owner / Data Steward; OpenMetadata's team ownership), recap card linking governance-101 a5; (2) glossary terms bound to columns, review workflow (OpenMetadata Draft -> approved by reviewers; DataHub lifecycle stages), certification badges and tiers; (3) central vs federated ownership, contested: data mesh vs Allamaraju. Build-along: 5 glossary terms with owners (the three weekly sales terms + gross margin + active member). Artifact: glossary.

**s3 Lineage: the graph behind every dashboard** (yellow). Parts: (1) table vs column lineage, and joins as INDIRECT; (2) three ways to get lineage: parsed (SQL, dbt ref), emitted (OpenLineage run events), manual; and where each lies (dynamic SQL, SELECT *, Python models, spreadsheets, dark edges); (3) OpenLineage object model: run, job, dataset, facets, columnLineage facet, naming; Marquez as reference implementation. Build-along: map Ferngrove order-to-dashboard by hand, then write it as one OpenLineage START and COMPLETE event pair with a columnLineage facet. Artifact: lineage graph. Links: observability b7, analytics-engineering b4, data-pipelines 01.

**s4 The bench: blast radius before the change** (orange). Full bench. Parts: (1) blast radius as a graph walk (BFS), true vs reported; (2) the ladder r0 -> r5; (3) the two traps and why they fail in opposite directions. Build-along: run the canon change through the ladder, then pick your own change and write the blast-radius report (owners to notify, consumers to warn, what the graph cannot see). Artifact: blast-radius report. Links: data-incident-response b2, observability b7.

**s5 Open tools: OpenMetadata vs DataHub, and when to buy** (orange). Parts: (1) architecture of each (side by side); (2) what each does well for Ferngrove's checklist (lineage capture paths, glossary workflow, ownership types, APIs); (3) managed and commercial options as a category, build vs buy factors; installing either is Self-study (Docker). Build-along: score both against Ferngrove's needs checklist (weights constructed). Artifact: tool decision note. Re-verify releases.

**s6 Adoption: the first place people look** (red). Parts: (1) the catalog as a product with users (jobs to be done: find, trust, change safely); (2) embedding where people work (BI tool badges, Slack/Teams answers, dbt docs links, PR checks that print blast radius); (3) usage metrics: search success, share of certified assets, owner coverage, questions answered in the catalog; vendor adoption statistics have no method, so measure your own. Capstone: Ferngrove's catalog starter kit, scored (r0 vs r5 numbers). Artifact: 90-day plan.

---

## Not covered (honest list)

- Installing and operating OpenMetadata or DataHub (Docker quickstarts): Self-study only, needs a laptop with Docker.
- Privacy classification, legal inventories, DPIAs: learn-data-governance s3.
- dbt modelling, tests and exposures in depth: learn-analytics-engineering.
- Incident response once data is already broken: learn-data-incident-response, learn-data-observability.
- Vendor feature comparisons and rankings of commercial catalogs.
- Real adoption statistics: none found with a stated method.
- DataHub certification, OpenMetadata open-source certification levels (only Collate docs read).
- Real company lineage data: the Ferngrove graph is constructed; jaffle-shop has no licence.

---

## Citation appendix (exact form for pages)

- OpenLineage, Object model and Run cycle, openlineage.io/docs/spec (read 2026-11-16)
- OpenLineage, Column lineage dataset facet 1-2-0, openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet (read)
- OpenLineage, Naming conventions, openlineage.io/docs/spec/naming (read)
- OpenLineage, Integrations (Airflow, Spark, dbt, Flink), openlineage.io/docs/integrations (read)
- Marquez project, marquezproject.ai and github.com/MarquezProject/marquez (read)
- dbt docs: ref, sources, exposures, column-level lineage, docs.getdbt.com (read)
- DataHub docs: architecture, metadata serving, ingestion, lineage, SQL parsing, OpenLineage, ownership types, business glossary, domains, data products, docs.datahub.com (read)
- OpenMetadata docs: high-level design, minimum requirements, lineage ingestion, data lineage guide, glossary and approval, data ownership, tiers, domains, docs.open-metadata.org (read)
- OpenMetadata releases, DataHub releases, GitHub (read 2026-11-16)
- Z. Dehghani, Data Mesh Principles and Logical Architecture, martinfowler.com, 2020 (read)
- S. Allamaraju, The broken state of data (counterpoint), subbu.org, 2021 (read)
- DAMA International, DAMA-DMBOK2 ch. 12 Metadata Management (reported, via study material)
- Dataedo, Why data catalog projects fail, 2025 (vendor)
- Microsoft Learn, Purview Unified Catalog retirement notice (read)
