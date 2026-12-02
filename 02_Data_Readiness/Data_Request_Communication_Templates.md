# Aureole BI Initiative — Data Collection Communication Templates (`A–F`)

- **Document Status:** `COPY-READY DRAFTS — DO NOT SEND UNTIL REVIEWED BY PROJECT LEAD`
- **Rules Applied:** Zero invented recipient names or email addresses (`<Placeholder>` brackets used throughout); zero fabricated approvals; enforces pre-anonymisation (`CUST_*`, `ENG_*`), approved company transfer channels, minimal data scope (`CP-03`), and explicit confirmation that **zero ingestion starts before written authorisation**.
- **Reference Tracker:** [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx)
- **Date:** `2026-12-02`

---

## Template A: Management Meeting Request

**Subject:** Request for 40-Minute Walkthrough: Aureole BI Technical Milestone & Pilot Readiness Confirmations (`MC-01`–`MC-06`)

- **To:** `<Managing Director / Executive Leadership / APE Operations Head>`
- **Cc:** `<Group Finance & Accounts Lead / BI Implementation Team>`

Dear `<Name / Title>`,

Following completion of the Stage 3A technical database validation for the proposed **Aureole Process Equipment (APE) Service Operations Analytics Pilot** (validated on PostgreSQL 16.14 in an isolated development environment with zero company data accessed), we would like to schedule a **40-minute management walkthrough** at your convenience (`<Proposed Date / Time Options>`).

**Meeting Objectives:**
1. Share a concise summary of the BI pilot scope and validated Stage 3A database foundation.
2. Confirm the six prerequisite governance and operational questions (`MC-01` through `MC-06`): legal entity scope, APE AMC and service logging processes, accounting/ERP systems used, formal Pilot #1 approval, Management Sponsor appointment, and Data Owner authority.
3. Agree roles, privacy/anonymisation boundaries (`CP-01`–`CP-04`), and next steps before requesting any sample operational records.

Attached for pre-read: `[Management_Walkthrough_Guide.md]` and `[Management_Meeting_Agenda.md]`. No company data extraction or system access has occurred or will occur prior to formal management approval.

Regards,
`<Sender Name / Role>`
`<Aureole BI Project Team>`

---

## Template B: Equipment Master (`PM01`) Data Request

**Subject:** Authorised Pre-Anonymised Sample Request (`PM01`): APE Equipment Master / Installed Base (`20–50` Rows)

- **To:** `<Confirmed APE Equipment Data Owner / Service or Sales Operations Head>`
- **Cc:** `<Management Sponsor / Data Governance Authority>` *(Only send after `MC-06` & `MC-04` authorisation)*

Dear `<Name / Title>`,

Pursuant to `<Reference to Written MC-06 / MC-04 Approval Date & Reference>`, we are requesting a **small, pre-anonymised sample (`20–50` representative rows)** from the **APE Equipment Master / Installed Base Register (`PM01`)** covering APE's major product families (Autoclaves, Pure Steam Generators, ETO Sterilizers, Distillation Plants).

**Requested Fields (where tracked, `CSV` or `.xlsx`):**
- Unique Equipment / Serial ID (`unit_id`), Model Type, Product Family, Chamber Capacity (Liters), Control Type (`PLC`/Microprocessor)
- **Anonymised** Customer ID (`CUST_0001`, `CUST_0002` — matching any `PM05` AMC sample), Industry Segment, Region & State/Country *(only)*
- Manufacturing Year *(optional)*, Dispatch Date, Installation Date *(leave blank if missing)*, SAT Date *(optional)*, Warranty Start/End Dates, Lifecycle Status

**Mandatory Privacy & Transfer Instructions:**
- **Do NOT include** customer legal names, street addresses, PIN codes, GSTINs, email addresses, contact person names, or phone numbers. Please retain the `Customer Name <-> CUST_xxxx` lookup internally.
- Include **Aureole Process Equipment (`APE`)** records only (exclude `APT`, `MAH`, `Auraazion`, or unrelated entities).
- Share strictly via `<Approved Company Secure Transfer Channel>`. Please note that **no ingestion into the development database will begin until file checks and formal Stage 3B readiness authorisation are completed**.

Regards,
`<Sender Name / Role>`

---

## Template C: Service Ticket (`PM06`) Data Request

**Subject:** Authorised Pre-Anonymised Sample Request (`PM06`): APE Service Tickets & Breakdown Log (`20–50` Rows)

- **To:** `<Confirmed APE Service Data Owner / Service Coordinator>`
- **Cc:** `<Management Sponsor / Data Governance Authority>` *(Only send after `MC-06` & `MC-02` authorisation)*

Dear `<Name / Title>`,

Pursuant to `<Reference to Written MC-06 Approval Date & Reference>`, we are requesting a **pre-anonymised sample (`20–50` tickets)** from the **APE Service Call / Breakdown Log (`PM06`)**, ideally matching equipment units included in the `PM01` sample across recent `12–24` months (spanning breakdowns, warranty calls, preventive visits, and closed/open tickets).

**Requested Fields (where available in your system, `CSV` or `.xlsx`):**
- Ticket ID (`ticket_id`), Equipment Serial / Unit ID (`unit_id`), Linked AMC Contract ID *(if applicable)*, Parent Ticket ID *(if repeat visit linked)*
- Reported Date/Timestamp, First Response Date *(if tracked)*, Resolved Date/Timestamp
- Ticket Type, Fault Description / Failure Category, Severity, Ticket Status, Warranty Claim Indicator (`Yes/No`), Downtime Hours *(optional)*
- **Anonymised** Assigned Engineer ID (`ENG_001`, `ENG_002` — if tracked in this log), and header Travel / Labour / Spare Parts Cost (INR) *(where available)*

**Mandatory Privacy & Transfer Instructions:**
- **Do NOT include** customer names, site contact phone numbers/emails, or engineer real names/payroll codes (`replace offline with ENG_001..`). Please scrub any phone numbers or client names from free-text resolution remarks.
- Share strictly via `<Approved Company Secure Transfer Channel>`. **No ingestion will begin before formal authorisation and readiness checks.**

Regards,
`<Sender Name / Role>`

---

## Template D: AMC Register (`PM05`) Data Request

**Subject:** Authorised Pre-Anonymised Sample Request (`PM05`): APE AMC Contract Register (`20–50` Rows)

- **To:** `<Confirmed APE AMC Data Owner / Service & Accounts Lead>`
- **Cc:** `<Management Sponsor / Data Governance Authority>` *(Only send after `MC-06` & `MC-02` authorisation)*

Dear `<Name / Title>`,

Pursuant to `<Reference to Written MC-06 Approval Date & Reference>` and confirmation of APE AMC tracking (`MC-02`), we are requesting a **pre-anonymised sample (`20–50` contract records)** from the **AMC Contract Register (`PM05`)** representing Active, Pending/Upcoming, Expired, Renewed, and Cancelled/Terminated contracts (matching `PM01` units where possible).

**Requested Fields (where tracked, `CSV` or `.xlsx`):**
- Contract ID (`amc_contract_id`), Covered Equipment / Unit ID (`unit_id`), **Anonymised** Customer ID (`CUST_0001..` consistent with `PM01`)
- Contract Type / Tier, Contract Start Date, Contract End Date, Annual Fee (INR) *(clarifying GST-exclusive/inclusive basis)*, Entitled PM Visits, Renewal / Lifecycle Status

**Mandatory Privacy & Transfer Instructions:**
- Replace client names with the **same deterministic `CUST_xxxx` surrogate IDs** used in `PM01`; omit customer addresses, contacts, and bank/tax details.
- Deliver strictly via `<Approved Company Secure Transfer Channel>`. **No database loading will occur prior to formal authorisation.**

Regards,
`<Sender Name / Role>`

---

## Template E: Warranty Documentation (`PM04`) Request

**Subject:** Authorised Documentary Policy Request (`PM04`): Standard APE Equipment Warranty Terms & Clauses

- **To:** `<Confirmed APE Sales Head / Service Leadership / Data Owner>`
- **Cc:** `<Management Sponsor / Data Governance Authority>` *(Only send after `MC-06` authorisation)*

Dear `<Name / Title>`,

Pursuant to `<Reference to Written MC-06 Approval Date & Reference>`, we are requesting copies or approved written summaries of **APE's standard warranty policy and terms (`PM04`)** *(note: this is a documentary/policy review rather than a transactional data extract)*.

**Documents / Policy Details Needed:**
- Current standard Warranty Policy document (PDF/Word), standard Sales Quotation Terms & Conditions clauses, or an approved summary policy table across product families
- Standard warranty duration (`months`) by product family/model and historical policy changes (`effective_from` dates) if revised recently
- Exact warranty start-date rule (dispatch date vs. installation date vs. SAT date) and end-date calculation rule
- Coverage conditions (`parts`, `labour`, `travel/lodging`) and standard exclusions (consumables such as gaskets/heaters, utilities, third-party repairs)

**Privacy Guard:**
- If sharing warranty clauses from a standard quotation or contract template, **please redact any specific customer name, site address, commercial order value, or negotiated discount pricing** prior to sharing via `<Approved Company Secure Transfer Channel>`.

Regards,
`<Sender Name / Role>`

---

## Template F: Data Authorisation & Anonymisation Confirmation

**Subject:** Formal Record of Permitted Scope, Data Ownership, Anonymisation & Approved Transfer Channel (`MC-06` / `CP-01`–`CP-04`)

- **To:** `<Designated Data Owner / Governance Authority>`
- **Cc:** `<Management Sponsor / IT Administrator / BI Implementation Team>`

Dear `<Name / Title>`,

To document formal compliance with Confidentiality Principles `CP-01`–`CP-04` prior to releasing any sample files for Stage 3B profiling, please confirm the details below by reply or signed checklist (`[Data_Governance_and_Anonymisation_Checklist.md]`):

1. **Named Data Owner(s):** `<Confirm Name/Role owning PM01, PM06, PM05, PM04>`
2. **Permitted Scope & Entity Boundary (`CP-03`, `CP-04`):** `<Confirm APE records only; 20–50 sample rows for PM01, PM06, PM05 + documentary PM04; exclude APT/MAH/other entities>`
3. **Anonymisation Method & Key Custody (`CP-02`):** Confirm customer names -> `CUST_0001..` and engineer names -> `ENG_001..` offline masking, PII removal (`address/phone/email/GST`), and confirm the real-identity cross-walk stays exclusively inside APE internal custody.
4. **Approved Transfer Channel & Storage:** `<Specify approved company SharePoint / SFTP / encrypted internal drive — never public email or Git>`
5. **Pre-Ingestion Commitment:** The BI project team formally confirms that **no data ingestion or database loading will start** until signed `MC-06` authorisation is recorded and all mandatory Stage 3B entry gates pass.

Please confirm or amend items 1–4 above so we may log formal readiness in [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx).

Regards,
`<Sender Name / Role>`
