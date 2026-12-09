# Aureole BI Governance & Analytics Workbench (`workbench/`)

Interactive read-only governance, KPI specification, PII gatekeeper, Stage 3B dry-run viewer, and isolated Track 2 sandbox BI workbench integrated cleanly from `data_science_practical_implementation` (Google AI Studio export).

> [!IMPORTANT]
> **Track Separation (`DEC-016`) & Governance Posture:**
> - Track 1 Stage 3B remains **`BLOCKED`** (`MC-01`–`MC-06` `0/6` confirmed, `0` real APE files received, `0/52` requirements approved, `0/9` KPIs approved, `Stage 5` `NOT STARTED`).
> - `REQ-KPI-03` (`MTBF`) has zero executable SQL (`BLOCKED — PENDING DEFINITION`). `REQ-KPI-09` (`Spare Parts`) stays disabled (`CONDITIONAL TIER 2`).
> - Track 2 (`AureoleBI_Project_Handover/`) dashboards display **`SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA`**.

---

## Setup & Commands

```powershell
Set-Location D:\AureoleBI\workbench
npm install
npm run lint     # TypeScript strict typecheck (tsc --noEmit)
npm test         # Node unit tests (gatekeeper, parsers, safe repo-path containment)
npm run build    # Production Vite frontend build -> workbench/dist/
npm run dev      # Start local Express + Vite dev server on http://127.0.0.1:3000
```

## Security & Architecture Notes

- All repository artifact reads in `server.ts` resolve through `resolveSafeRepoPath` and `readRepoTextSafe` (`src/lib/repoPath.ts`), enforcing `path.relative` + `fs.realpath` containment strictly inside seven read-only subtrees (`00_Project_Management/Production_Readiness/`, `00_Project_Management/Business_Acceptance/`, `03_Database_Architecture/`, `04_Independent_Demo_Platform/`, `AureoleBI_Synthetic_Stage3B_DryRun/`, `scripts/ingestion/fixtures/`, `AureoleBI_Project_Handover/`).
- Server binds `127.0.0.1:3000` by default (`HOST` / `PORT` in `.env.example`).
- Does not modify any Track 1 protected baseline, SQL DDL, or SHA-256 manifest.
