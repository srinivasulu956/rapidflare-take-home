# NVIDIA Marketplace — datasheet → Excel catalog

**20 datasheet PDFs in, one Excel catalog out, in a single run. No LLM calls in the pipeline.**

| | |
|---|---|
| 📄 Input | 20 PDFs (Jetson / IGX modules + 5 partner systems) in [`datasheets/`](datasheets) |
| 📊 Output | [`output/nvidia_marketplace_catalog.xlsx`](output/nvidia_marketplace_catalog.xlsx) |
| ✅ Coverage | **466 of 466** spec rows extracted · **0** unmapped attributes |
| 🔎 Traceability | **Every value** has its source PDF + page |
| ⚠️ Quality checks | **14 datasheet issues** found automatically (2 High, 10 Medium, 2 Low) |
| 🤖 Agent test | 5 demo queries, **all answers checked correct** against the catalog |

## Run it

```bash
pip install -r requirements.txt
python run_pipeline.py
```
No local Python? **Code → Codespaces → Create codespace**, then run the same 2 commands.

## How it works

```mermaid
flowchart LR
    A[20 PDFs] --> B[Read tables<br/>+ page numbers]
    B --> C[Text → numbers<br/>'7–15 W' → 7, 15]
    C --> D[1 row per product<br/>83 typed columns]
    D --> E[Data-quality checks]
    E --> F[(Excel, 4 sheets)]
    F --> G[Claude agent<br/>answers + cites]
```

`pipeline/extract.py` → `values.py` → `catalog.py` (+ `columns.py` schema) → `checks.py` → `workbook.py`. Libraries: `pdfplumber`, `openpyxl`.

## Catalog design: 4 sheets, each answers one question

| Sheet | Question it answers | Design choice |
|---|---|---|
| **Catalog** | Which product fits? | 1 row per product. **Numbers stored as numbers** (`7–15 W` → min 7, max 15) so "under 20 W" is a real filter. Units live in headers. |
| **Specs** | Where is this value from? | Every value **as written**, plus **PDF + page**. Nothing lost. The agent cites from here. |
| **Data Issues** | What shouldn't we trust blindly? | Conflicts and gaps found in the datasheets, with severity and source. |
| **Column Guide** | What does this column mean? | Unit, source attribute, fill rate and meaning for all 83 columns. |

**Key judgment calls**
- **Look-alike specs kept apart.** A module's *power envelope* ≠ a system's *power consumption* ≠ *input voltage*. Chip *junction / TTP* temperature ≠ *ambient* operating temperature.
- **Super mode** figures get their own columns, so they're never mixed with standard ones.
- **Blank = "not stated".** Nothing is guessed. `0` only appears where the datasheet says 0.
- **Products are typed and linked:** module / dev kit / board kit / partner system, plus the module family and the exact module inside each partner box.

## What the checks caught

- 🔴 **Neousys NRU-120S says 22 TOPS, but its own module (AGX Xavier 32GB) says 32 TOPS.** Dense vs sparse: don't compare blindly.
- 🔴 **13 of 15 TOPS figures don't say sparse or dense,** so ranking by TOPS can mislead.
- 🟡 **IGX Orin 700's summary says 125 W, but its table has no power value.**
- 🟡 **AI Blox lists identical shock and vibration ratings,** likely a copy error.
- 🟡 **Missing key specs:** no TOPS for Jetson Nano / TX2, no wattage for Seeed / Vecow.

## Limits (honest)

| Area | Limit | Fix with more time |
|---|---|---|
| Summary text | Facts only in prose (125 W, $249, Wi-Fi 6E) aren't extracted | LLM extraction, then human review |
| Text fields | Dimensions, certifications and ratings stay text | Parse into numbers / lists |
| TOPS | Sparse / dense not normalized | Explicit "basis" column on every row |
| Mapping | Exact attribute names; a new vendor's synonym ("RAM") is reported as unmapped, not lost | LLM-suggested mapping, approved once |
| **Different layout** | Borderless tables, multi-SKU sheets and scanned PDFs **won't parse**, but are **reported as warnings, never silent wrong values** | A layout adapter per format |

**Where an LLM helps:** it *proposes* (column mappings, prose facts, odd layouts) and the deterministic pipeline *validates*, so the Excel output stays reproducible.

## Reviewing my own catalog

- **Sparse:** modules and systems use different specs. I'd split the Catalog into **Modules** and **Systems** sheets with a shared core.
- **Duplicates:** `PoE: Yes` + `PoE ports: 2` say the same fact twice. Keep the count only.
- **Partner systems** should inherit their module's specs, marked "inherited".
- **Agent mis-cited one page in testing.** Per-cell pages live in Excel comments the agent can't read. Fixed with an instruction to cite from the Specs sheet ([`agent/instructions.md`](agent/instructions.md), rule 11).

## Scaling to many companies

1. **Layout adapters:** detect the datasheet format and reuse the same parser and checks.
2. **Schema as config per industry,** with new attribute names going to a review queue (LLM-suggested).
3. **Data Issues as a QA queue,** resolved before any demo.
4. **Demo queries as regression tests,** re-run on every new catalog.
5. **CI:** drop in PDFs, and the catalog plus issue report are published to the agent.

## Repo

```
datasheets/      source PDFs
pipeline/        extract · values · columns · catalog · checks · workbook
run_pipeline.py  entry point
output/          generated Excel catalog
agent/           demo agent instructions
```

**AI use:** Claude helped read the datasheets, design the schema, write and review the code, and test the agent. **The pipeline itself makes no AI calls.**
