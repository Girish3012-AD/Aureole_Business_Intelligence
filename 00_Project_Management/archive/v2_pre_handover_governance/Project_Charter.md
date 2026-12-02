# Aureole Group BI & Data Science Initiative — Project Charter

**Project Name:** Aureole Group Business Intelligence & Data Science Initiative  
**Document Status:** `PROPOSED` (Pending Management Sponsor Sign-Off — `MC-04`, `MC-05`)  
**Date:** 2026-12-01  

---

## 1. Purpose & Strategic Objectives

Establish a scalable, evidence-based Business Intelligence and Data Science framework for the Aureole Group, beginning with a focused, measurable pilot and expanding only after verified business value is demonstrated.

Core management objectives:
1. Understand business and operational performance across confirmed entities.
2. Monitor operational activities, bottlenecks, and avoidable costs.
3. Improve customer service, warranty management, AMC profitability, and spare-parts planning.
4. Establish reliable, governed, anonymised data foundations before attempting predictive analytics.

## 2. Proposed Pilot Scope (`MC-04` Pending)

- **Target Entity:** Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE)
- **Pilot Domain:** Installed-equipment fleet management, field service operations, warranty cost control, spare-parts usage, and AMC contract analytics.
- **Explicit Exclusions (Until Stage 9 & `MC-01`):** Adyukta Foods (`CR-05`), Mackea Protech (`CR-07`), Horus International (`CR-07`), and non-commercial entities (`CR-06`).

## 3. Dual-Workstream Governance

- **Workstream A (Technical Preparation):** Independent architecture, schema design, data dictionary, validation rules, and isolated synthetic test fixtures. Does not require confidential company data.
- **Workstream B (Company Validation):** Management confirmations (`MC-01`–`MC-06`), NDA/authorisation sign-off, and anonymised sample data extraction. Mandatory gate before Stage 3B, Stage 4, or any production BI/ML.

## 4. Non-Negotiable Data Governance Principles

1. **No Fabrication:** Never present synthetic or benchmark data as Aureole company performance.
2. **Written Authorisation (`CP-01`):** No internal data extraction without `MC-06` Data Owner sign-off.
3. **Mandatory Anonymisation (`CP-02`):** Replace customer names/contacts and engineer PII with surrogate IDs (`CUST_001`, `ENG_001`) prior to ingestion.
4. **Entity Isolation (`CP-04`):** Keep each legal entity's data model isolated unless explicitly approved for Group reporting.
