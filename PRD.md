## PRD: Canadian Pay Converter + After-Tax Estimator (Minimal Web App)

### 1) Summary

A lightweight single-page web app that lets someone enter a pay rate in any one of these periods and instantly see:

* the equivalent amounts in the other periods (based on a configurable work schedule), and
* the estimated take-home (after tax) for each period in a side-by-side display.

Supported periods (gross + net shown for each):

* Hourly
* Daily
* Weekly
* Bi-weekly
* Monthly
* Per 8 months
* Annual

### 2) Problem

People often get an offer or rate in one cadence (hourly, annual, etc.) and need to quickly convert it to others and understand approximate take-home pay under Canadian rules, without using a heavyweight calculator.

### 3) Goals

* One input updates everything else instantly.
* Work schedule assumptions are explicit and editable.
* After-tax numbers are consistent across all periods by annualizing once, then converting back.
* Works for all provinces/territories, including special handling for Quebec.

### 4) Non-goals (MVP)

* Filing-accurate tax return calculation (deductions/credits beyond a small set).
* Multi-income households, spousal credits, dividend/capital gains, etc.
* Employer payroll admin features.

### 5) Target user

* Someone comparing job offers, contract rates, or budgeting pay.

### 6) Core assumptions and definition of “after-tax”

**After-tax (net)** is estimated as:

[
\text{Net} = \text{Gross} - \text{Income tax} - \text{CPP/QPP} - \text{EI} - \text{QPIP (QC only)}
]

Using official annual parameters for the chosen tax year, defaulting to 2026. ([Canada][1])
Notes shown in UI:

* “Estimate for employment income; actual paycheque withholding varies.”
* “Does not include RRSP, benefits, union dues, childcare deductions, etc.”

---

## 7) Functional requirements

### 7.1 Inputs

**Pay inputs (editable):**

* 7 numeric inputs (one per period). User can edit any one; the app treats the last edited field as the “driver”.

**Work schedule (editable):**

* Hours per day (default: 8)
* Days per week (default: 5)
* Weeks per year (default: 52)

**Tax settings (editable):**

* Tax year (default: 2026)
* Province/territory of residence (default: user selection; no geo-detection in MVP)
* Quebec toggle is implicit via province selection

**Advanced (collapsed by default):**

* “Treat as employee” vs “self-employed” (simple toggle; see enhancements section if you want to keep MVP smaller)

### 7.2 Outputs

For each period row, show:

* Gross amount (input)
* Estimated net amount (read-only)
* Optional small annotation: effective rate for that period (net/gross)

Also show a compact annual summary:

* Annual gross
* Annual net
* Total deductions breakdown: income tax, CPP/QPP, EI, QPIP

### 7.3 Interaction details

* Editing any pay box recalculates all other boxes immediately (no submit).
* Formatting:

  * Currency with 2 decimals
  * Thousands separators
* Validation:

  * No negatives
  * Empty input treated as 0
  * Very large values allowed but show a warning if annualized income exceeds a configurable threshold (for performance and “this is an estimate” messaging).

---

## 8) Conversion logic (gross)

### 8.1 Annualization factors

Let:

* (h) = hours/day
* (d) = days/week
* (w) = weeks/year

Conversions to annual gross:

* From hourly: (\text{Annual} = \text{Hourly} \cdot h \cdot d \cdot w)
* From daily: (\text{Annual} = \text{Daily} \cdot d \cdot w)
* From weekly: (\text{Annual} = \text{Weekly} \cdot w)
* From bi-weekly: (\text{Annual} = \text{Biweekly} \cdot \frac{w}{2}) (default (= 26) if (w=52))
* From monthly: (\text{Annual} = \text{Monthly} \cdot 12)
* From per 8 months: (\text{Annual} = \text{Per8Months} \cdot \frac{12}{8})
* From annual: (\text{Annual} = \text{Annual})

Then compute all other gross periods by reversing these formulas.

### 8.2 Rounding rules

* Internal calculations in cents (or high precision), display rounded to 2 decimals.

---

## 9) Tax engine (Canada)

### 9.1 Data sources

Use official parameter tables and rates published by:

* Canada Revenue Agency payroll deduction formulas (T4127, effective Jan 1, 2026) for federal + all provinces/territories except Quebec, plus CPP/QPP, EI, and QPIP parameters. ([Canada][1])
* Revenu Québec for Quebec income tax brackets/rates and Quebec basic personal amount. ([Revenu Québec][2])

### 9.2 Federal income tax (2026)

Use the official bracket thresholds and rates (annual taxable income). ([Canada][1])

Implementation approach (simple and fast):

* Store arrays for:

  * thresholds (A_i)
  * marginal rates (R_i)
  * constants (K_i)

Then compute **basic federal tax** using the CRA-provided bracket form:

[
T_{federal_basic} = R_i \cdot A - K_i
]

(where (A) is annual taxable income and (i) is the bracket index). ([Canada][1])

**Basic personal amount (federal, 2026)**
Implement the BPA phase-out exactly as specified (depends on net income proxy (NI)). ([Canada][1])
For MVP, you can set (NI \approx A) (annual taxable income) and document this assumption.

**Canada employment amount (2026)**
Use the indexed amount and credit logic as described (cap at the indexed amount). ([Canada][1])

### 9.3 Provincial/territorial income tax (all except Quebec)

Same structure as federal: for each province/territory store thresholds, rates (V_i), constants (KP_i), then:

[
T_{prov_basic} = V_i \cdot A - KP_i
]

Tables for 2026 are listed in the CRA formulas document. ([Canada][1])

### 9.4 Quebec income tax (2026)

Use Quebec’s 2026 taxable income thresholds and rates: ([Revenu Québec][2])

[
T_{qc_basic} = \sum_{brackets} (\text{income in bracket}) \cdot (\text{rate})
]

Also apply the Quebec basic personal amount ($18,952 for 2026) as a non-refundable credit at the lowest rate (MVP assumption). ([Revenu Québec][3])

### 9.5 CPP/QPP (2026)

Compute pension contributions using the official yearly maximums and rates. ([Canada][1])
Key parameters (2026):

* YMPE (= 74{,}600)
* Basic exemption (= 3{,}500)
* CPP (outside Quebec) total employee rate (= 5.95%)
* QPP (Quebec) total employee rate (= 6.30%)
* Second additional contribution applies up to YAMPE (= 85{,}000) at (4%) on the applicable slice. ([Canada][1])

### 9.6 EI (2026)

Use EI maximum insurable earnings and employee rates (QC has a different EI rate). ([Canada][1])

### 9.7 QPIP (Quebec only, 2026)

For Quebec residents, include QPIP using the official maximum insurable earnings and employee rate. ([Canada][1])

### 9.8 Output consistency rule

To keep outputs consistent across all period rows:

1. Convert the driving input to **annual gross**
2. Compute **annual net**
3. Convert annual net back to each period using the same time factors

---

## 10) UX requirements (minimal but polished)

* Single column list of periods; each row:

  * Left: editable gross
  * Right: net (read-only)
* A small “Assumptions” drawer:

  * Hours/day, days/week, weeks/year
  * Province, tax year
* A breakdown drawer:

  * Income tax, CPP/QPP, EI, QPIP
* Mobile-friendly layout (stack gross above net per row)

---

## 11) Non-functional requirements

* Performance: recompute in under 16ms for typical inputs (feel instant).
* Privacy: no account; no server storage; everything in-browser.
* Accessibility: keyboard navigable, proper labels, SR-friendly error messages.
* Reliability: deterministic results, stable rounding.

---

[1]: https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html "Payroll Deductions Formulas - 122nd Edition Effective January 1, 2026 - Canada.ca"
[2]: https://www.revenuquebec.ca/en/citizens/income-tax-return/completing-your-income-tax-return/income-tax-rates/?utm_source=chatgpt.com "Income Tax Rates"
[3]: https://www.revenuquebec.ca/en/businesses/source-deductions-and-employer-contributions/employers-kit/principal-changes-for-2026-employers-kit/?utm_source=chatgpt.com "Principal Changes for 2026 – Employer's Kit"
