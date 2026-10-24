# Lead Tracker Schema

Use this schema as a proposed record structure. It does not assert that a CRM, database, or automated sync currently exists.

| Field | Type / example | Rule |
|---|---|---|
| `lead_id` | Stable text ID | Unique per organization/contact record |
| `company_name` | Text | Required when known; never invent |
| `company_url` | URL | Prefer official public business page |
| `country` | Text or `UNKNOWN` | Record evidence and check date |
| `business_stage` | Text or `UNKNOWN` | Distinguish fact from inference |
| `buyer_role` | Text or `UNKNOWN` | Role evidence only; avoid guessing identity |
| `buyer_evidence_url` | URL or `UNKNOWN` | Public, appropriate business source |
| `service_fit` | Controlled text | Name the relevant proposed service |
| `need_evidence` | Text | Explain the actual signal and its limitations |
| `source_url` | URL | Source supporting the key claim |
| `checked_at` | ISO date | Date the source was checked |
| `evidence_type` | `FACT`, `INFERENCE`, `UNKNOWN` | Apply per material claim |
| `confidence` | High / medium / low / unknown | Explain basis where material |
| `qualification_status` | `qualified`, `needs_review`, `rejected` | Include decision rationale |
| `qualification_reason` | Text | Required for hold/reject decisions |
| `outreach_status` | Controlled text | Track only actions that actually occurred |
| `approval_reference` | Text or `UNKNOWN` | Link or note the exact approval, if any |
| `do_not_contact` | Boolean | Respect opt-outs and explicit restrictions |
| `outcome` | Controlled text or `UNKNOWN` | Do not infer replies, meetings, wins, or revenue |
| `outcome_evidence_url` | URL or `UNKNOWN` | Evidence supporting reported outcome |
| `last_reviewed_at` | ISO date | Support stale-record review |

## Data-quality rules
- Missing data is `UNKNOWN`, not zero.
- Deduplicate organizations and contacts without merging uncertain identities.
- Keep source URL and check date with material claims.
- Minimize personal data; prefer business-role information.
- Never store passwords, secrets, sensitive client files, or unnecessary personal details.
- Do not mark a prospect as contacted unless the action is verified.
- Do not record a client win or revenue without evidence.
- A do-not-contact flag blocks future outreach until an explicit, appropriate basis to revisit is established.

## Suggested reporting measures
Report counts by stage only when records are actually present and current. Show the denominator, reporting period, and source for conversion rates. If data is absent or incomplete, report `UNKNOWN` or `DATA GAP`, not a fabricated zero-performance conclusion.
