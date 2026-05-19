<!--
SPDX-License-Identifier: MIT
File: methodology/PIR-METHODOLOGY.md
-->

# Priority Intelligence Requirements (PIR) Methodology

> **Purpose.** Define how OMNISCIENT determines what is *worth collecting* and *worth elevating*. PIRs are the spine: every item in every dossier maps to at least one PIR, and PIR coverage is rolled forward across cycles so that under-collection is visible before it becomes a blind spot.

This document defines the canonical **7-PIR template**, weighting model, sector-customization presets, and the rolling-window coverage check.

---

## 1. What is a PIR?

A Priority Intelligence Requirement is a question the operator needs answered to make decisions. PIRs:

- Are **declarative** ("Threats targeting X using technique Y"), not interrogative.
- Are **scoped to the organization** (its sector, stack, geography, regulatory exposure).
- Have a **stable weight** that sums across all PIRs to **1.00**.
- Drive both **collection** (what feeds to pull) and **scoring** (what to elevate).

A piece of collection that answers no PIR is not "bad" — it is *not yet prioritized*. It gets demoted to P3 with an explicit note (`no PIR mapping`). If the same un-mapped class of item recurs across cycles, that is a signal that a new PIR may be needed.

---

## 2. Canonical 7-PIR template

The default template ships with 7 PIRs covering the surfaces most CTI programs need. Adopters customize the *content* of each PIR (e.g. tech stack vendors, peer-sector list) without changing the *slot semantics* — this keeps cross-org comparison and template reuse possible.

| PIR   | Slot semantics                                                              | Default weight |
|-------|------------------------------------------------------------------------------|----------------|
| PIR-1 | Sector-targeted ransomware / extortion campaigns                            | 0.20           |
| PIR-2 | Identity & credential attacks against operator-relevant tech stacks         | 0.20           |
| PIR-3 | Vulnerability disclosures with active or impending exploitation             | 0.15           |
| PIR-4 | Nation-state / APT activity against the operator's sector or adjacency      | 0.15           |
| PIR-5 | Insider-threat tradecraft & data-exfiltration patterns                      | 0.10           |
| PIR-6 | Endpoint / EDR / cloud-defense evasion technique evolution                  | 0.10           |
| PIR-7 | Regulatory, legal, and disclosure obligations affecting cyber operations    | 0.10           |
|       | **Total**                                                                    | **1.00**       |

> Weights must sum to **1.00 ± 0.001**. Adopters who add an 8th PIR (common: supply-chain, OT/ICS adjacency) must rebalance the rest.

### Slot semantics in detail

**PIR-1 — Sector ransomware / extortion.** Tracks ransomware ecosystem activity against your declared sector. Drives the campaign tracker and adversary-emulation queue. Slots: ecosystem actors (operators, affiliates, IABs), TTPs, victim disclosures, leak-site updates.

**PIR-2 — Identity & credential attacks.** Tracks credential markets, MFA bypass tradecraft, helpdesk-impersonation patterns, identity-provider compromise. Maps directly to the operator's specific IdP / IAM stack.

**PIR-3 — Vulnerability & active exploitation.** Tracks CVEs in the operator's stack, with a strong bonus for CISA KEV additions, in-the-wild exploitation reports, and PoC release. The active-exploitation multiplier (`×1.3`) lives here.

**PIR-4 — Nation-state / APT activity.** Tracks APT campaigns against your sector or its adjacencies (e.g. peer-sector, supplier-sector, regulator). Geopolitical context drives this PIR's interpretation: a quiet Russia cycle still requires Russia-PIR coverage tracking.

**PIR-5 — Insider threat & data exfiltration.** Tracks insider-tradecraft research, data-broker activity, sanctioned-leak forums. Historically a chronic-low PIR; that's expected — flag it, don't fix it by elevating noise.

**PIR-6 — Endpoint / EDR / cloud-defense evasion.** Tracks offensive tooling evolution: AV/EDR bypasses, BYOVD, LOLBin trends, cloud-trust abuse, post-exploitation frameworks.

**PIR-7 — Regulatory & legal.** Tracks disclosure obligations, enforcement actions, sectoral cyber-rule changes. Lower base weight, but a single regulatory development can become a tear-line lead.

---

## 3. Sector customization presets

The slot semantics are stable; the **content** of each PIR is sector-specific. Below are five starter presets. Adopters should drop these into their `config/pirs.yaml` and tune.

### 3.1 Financial services

```yaml
PIR-1: "Ransomware / extortion campaigns targeting banks, insurers, asset managers, fintech"
PIR-2: "Identity-targeting tradecraft against {idp_vendor}, {mfa_vendor}, M365 / Workspace tenants"
PIR-3: "Active exploitation of {perimeter_vendors}, {edr_vendor}, {siem_vendor}, finance-software CVEs"
PIR-4: "Nation-state APT activity against financial sector or its supply chain"
PIR-5: "Insider tradecraft in trading, wire transfer, customer-data exfil"
PIR-6: "Endpoint / cloud evasion observed against financial-sector defenders"
PIR-7: "SEC, OCC, GLBA, NYDFS-500, EU DORA disclosure rules and enforcement"
```

### 3.2 Healthcare / HDOs

```yaml
PIR-1: "Ransomware against hospitals, payors, life-sciences, clinical-research"
PIR-2: "Identity attacks against EHR systems, clinician SSO, telehealth platforms"
PIR-3: "Active exploitation of medical-device, EHR, HIE, HL7/FHIR infrastructure"
PIR-4: "Nation-state activity targeting HHS, NIH, CDC, pharma R&D"
PIR-5: "PHI exfiltration tradecraft, prescription-data brokerage"
PIR-6: "Detection evasion in clinical / OT-adjacent endpoint environments"
PIR-7: "HIPAA, HHS OCR enforcement, HITECH breach notification, FDA SBOM"
```

### 3.3 Defense industrial base

```yaml
PIR-1: "Ransomware targeting primes, suppliers, R&D contractors"
PIR-2: "Credential-targeting against DOD, CMMC environments, CAC/PIV"
PIR-3: "Exploitation of cleared-defense stack: SIPR-adjacent, secure messaging, document mgmt"
PIR-4: "Nation-state APT activity against DIB and its supply chain (PLA, GRU, MOIS, RGB)"
PIR-5: "Cleared-personnel insider risk, document-exfil tradecraft"
PIR-6: "ICS / OT evasion, weapons-system network bridging"
PIR-7: "CMMC, DFARS 252.204-7012, ITAR, EAR, DCSA reporting"
```

### 3.4 Tech / SaaS

```yaml
PIR-1: "Ransomware / data-extortion against SaaS providers and downstream customers"
PIR-2: "Identity attacks against Okta/Azure AD, SSO tenants, OAuth abuse"
PIR-3: "Active exploitation of cloud-native stack: K8s, IaC, container runtimes"
PIR-4: "Nation-state activity targeting tech supply chain (open-source repos, build infra)"
PIR-5: "Source-code and customer-data exfiltration tradecraft"
PIR-6: "Cloud-trust abuse, federation token theft, supply-chain detection evasion"
PIR-7: "Federal cyber-incident reporting (CIRCIA), EU NIS2, state breach laws"
```

### 3.5 Manufacturing / OT

```yaml
PIR-1: "Ransomware against discrete + process manufacturing, plant-floor extortion"
PIR-2: "Credential targeting of OT engineering workstations, HMI logins, vendor-VPNs"
PIR-3: "Active exploitation of ICS protocols, PLC firmware, SCADA, vendor-managed gateways"
PIR-4: "Nation-state targeting of critical-manufacturing sector, IP theft"
PIR-5: "Insider IP exfiltration, third-party-integrator risk"
PIR-6: "OT-aware malware, Purdue-bridging tradecraft"
PIR-7: "TSA pipeline directives, EPA water-sector rules, CIRCIA OT scoping"
```

---

## 4. PIR weighting

The default weighting `0.20 / 0.20 / 0.15 / 0.15 / 0.10 / 0.10 / 0.10` reflects two empirical observations:

1. Most CTI programs derive >40% of their decision value from PIR-1 + PIR-2 (sector ransomware + identity attacks).
2. PIR-5 and PIR-7 are structurally under-served by open feeds; over-weighting them produces noise, not signal.

Adopters MAY rebalance, subject to two constraints:

- **Sum = 1.00 ± 0.001.**
- **No single PIR ≥ 0.35.** Above this threshold, the dossier collapses into a single-PIR briefing and loses cross-vector situational awareness.

Weights feed directly into the composite score (see `SCORING-METHODOLOGY.md`). A score that would otherwise be borderline P2 becomes P1 if it answers a high-weighted PIR.

---

## 5. Rolling-window coverage check

Every cycle records per-PIR item counts. A **7-day rolling window** of these counts is computed, and each PIR is rated:

| Status      | Trigger                                                                         |
|-------------|---------------------------------------------------------------------------------|
| `strong`    | 7d count ≥ 2× the PIR's 30d median                                              |
| `adequate`  | 7d count within ±50% of the PIR's 30d median                                    |
| `chronic-low` | 7d count < 0.5× the 30d median for ≥ 3 consecutive cycles                     |
| `blind`     | 7d count = 0 AND the PIR weight > 0.10                                          |

When a PIR is flagged `chronic-low`, the dossier MUST cite a `RECURRING` collection-requirement action item (see Section 23 of the BLUF spec). When a PIR is flagged `blind`, the next cycle MUST open a P0 collection-acquisition action item with a cost-band estimate.

### Underweight detection

A PIR is **underweight** when its rolling 30d share of total items is < 0.5× its weight. Example: PIR-3 with weight 0.15 should produce ~15% of items; if it's producing <7.5%, the operator either:

- Adds feeds against that PIR (cheap fix), or
- Re-evaluates whether the PIR weight reflects reality (doctrine fix).

The underweight check runs every cycle but is only escalated weekly (Mondays in `STANDARD` rotation), to dampen day-to-day noise.

---

## 6. Adding a custom PIR

Adopters who add an 8th, 9th, or 10th PIR follow this protocol:

1. **Name and slot.** Append as `PIR-8`, `PIR-9`, … Don't renumber existing PIRs.
2. **Weight.** Pull weight from existing PIRs proportionally; never inflate the total beyond 1.00.
3. **Coverage baseline.** First two weeks after adding a PIR, mark it `pilot` and exclude from `chronic-low` triggers.
4. **Sunset.** A PIR that produces 0 items for 30 consecutive days is automatically downgraded to `dormant` (excluded from coverage scoring) until re-activated.

---

## 7. PIR governance

- The PIR list is reviewed quarterly by the analyst lead (the role title varies by org).
- Weight changes >0.05 require a written justification stored alongside `config/pirs.yaml`.
- PIR additions and deletions are logged in `analyst-notes/pir-changelog.md`.
- The 7-day coverage report is generated automatically and surfaced in the dossier's Section 4 (PIR COVERAGE) and in the vault cockpit Dataview view.

> PIRs are the contract between the operator's reality and the OMNISCIENT collection. Treat them as living documents, but never as throwaway ones.
