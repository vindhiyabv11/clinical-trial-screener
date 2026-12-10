# Sample answers

Reports copied from the app (Source and Supporting text columns omitted for readability). Synthetic records are fictional test fixtures, not medical evidence. This is not medical advice.

---

## Q1: What do the eligible synthetic trials report about metformin and cardiovascular outcomes?

**Search date:** 2026-12-10 | **"Recent" =** published 2015 or later | **PubMed query:** (skipped, synthetic-only question)

### Screening decisions
| ID | Year | Decision | Failed rule / missing detail | Reason |
|---|---|---|---|---|
| SYN003 | 2021 | Needs review | total sample size | Required detail missing or unclear. |
| SYN008 | 2020 | Include | | Meets all screening rules. |
| SYN004 | 2014 | Exclude | Published 2015 or later | Published in 2014. |
| SYN006 | 2023 | Exclude | Sample size > 50 | Total sample size is 50. |
| SYN002 | 2022 | Include | | Meets all screening rules. |
| SYN007 | 2024 | Exclude | Randomised trial | Not a human randomised trial. |
| SYN001 | 2019 | Include | | Meets all screening rules. |
| SYN005 | 2020 | Exclude | Human participants | Animal/laboratory study. |

### Evidence table: synthetic fixtures (fictional)
| ID | Population | Intervention / comparator | Sample size | Outcome | Result as reported |
|---|---|---|---|---|---|
| SYN008 | 160 adults with type 2 diabetes | Metformin vs placebo | 160 | Myocardial infarction or stroke at 12 months | 6/80 vs 7/80 events, metformin vs placebo |
| SYN002 | 320 adults with type 2 diabetes | Metformin vs placebo | 320 | Cardiovascular death, myocardial infarction or stroke during 18 months | 24/160 vs 16/160 events, metformin vs placebo |
| SYN001 | 240 adults aged 40 to 75 years with type 2 diabetes | Metformin vs placebo | 240 | Composite of cardiovascular death, myocardial infarction and stroke at 18 months | 12/120 vs 20/120 events, metformin vs comparator |

### Evidence table: live PubMed (real)
No eligible studies.

### Plain-language synthesis
**Synthetic fixtures (fictional):** Eligible synthetic trials report mixed findings regarding cardiovascular outcomes with metformin compared to placebo [SYN008, SYN002, SYN001]. One trial reports fewer events with metformin (12/120 vs 20/120) [SYN001], another reports more events with metformin (24/160 vs 16/160) [SYN002], and a third reports a similar number of events (6/80 vs 7/80) [SYN008]. Confidence intervals and p values are not reported across these studies [SYN008, SYN002, SYN001], and findings do not establish causation [SYN002].

**Live PubMed (real):** No eligible studies.

### Limitations and missing evidence
- Short duration, lack of confidence intervals and p values, missing baseline risk and adherence data, mixed findings.
- Live PubMed search skipped: the question asks about the synthetic dataset only.

Screenshot: `docs/screenshots/03_q1_report.png`

---

## Q2: Which synthetic studies qualify under the screening rules?

**Search date:** 2026-12-10 | **"Recent" =** published 2015 or later | **PubMed query:** (skipped, synthetic-only question)

**Expected:** Include SYN001, SYN002, SYN008. Exclude SYN004 (2014), SYN005 (animals), SYN006 (exactly 50 participants), SYN007 (observational). SYN003 needs review (sample size missing). **The result matches.**

### Screening decisions
| ID | Year | Decision | Failed rule / missing detail | Reason |
|---|---|---|---|---|
| SYN003 | 2021 | Needs review | total sample size | Total sample size is not stated in the abstract. |
| SYN008 | 2020 | Include | | Meets all screening rules. |
| SYN006 | 2023 | Exclude | Sample size > 50 | Total sample size is 50. |
| SYN004 | 2014 | Exclude | Published 2015 or later | Published in 2014. |
| SYN007 | 2024 | Exclude | Randomised trial | Not a human randomised trial. |
| SYN005 | 2020 | Exclude | Human participants | Animal/laboratory study. |
| SYN002 | 2022 | Include | | Meets all screening rules. |
| SYN001 | 2019 | Include | | Meets all screening rules. |

### Evidence table: synthetic fixtures (fictional)
| ID | Population | Intervention / comparator | Sample size | Outcome | Result as reported |
|---|---|---|---|---|---|
| SYN008 | 160 adults with type 2 diabetes | Metformin vs placebo | 160 | Myocardial infarction or stroke at 12 months | 6/80 vs 7/80 events, metformin vs comparator |
| SYN002 | 320 adults with type 2 diabetes | Metformin vs placebo alongside usual care | 320 | Cardiovascular death, myocardial infarction or stroke during 18 months | 24/160 vs 16/160 events, metformin vs comparator |
| SYN001 | 240 adults aged 40 to 75 years with type 2 diabetes | Metformin vs placebo in addition to usual care | 240 | Composite of cardiovascular death, myocardial infarction and stroke at 18 months | 12/120 vs 20/120 events, metformin vs comparator |

### Evidence table: live PubMed (real)
No eligible studies.

### Plain-language synthesis
**Synthetic fixtures (fictional):** Findings are mixed across the synthetic studies [SYN001, SYN002, SYN008]. One study reported fewer composite cardiovascular events with metformin (12/120 vs 20/120) [SYN001], another reported more events with metformin (24/160 vs 16/160) [SYN002], and a third reported similar event rates (6/80 vs 7/80) [SYN008]. None of these studies establish causation or clear benefit or harm. Confidence intervals and p values are not reported in any of the abstracts [SYN001, SYN002, SYN008].

**Live PubMed (real):** No eligible studies.

### Limitations and missing evidence
- Lack of confidence intervals and p values, missing baseline characteristics, and short abstracts that do not establish causation.
- Live PubMed search skipped: the question asks about the synthetic dataset only.

Screenshot: `docs/screenshots/04_q2_report.png`

---

## Q3: Which recent PubMed trials investigate metformin and cardiovascular outcomes in adults with type 2 diabetes?

**Search date:** 2026-12-10 | **"Recent" =** published 2015 or later

**PubMed query used:** `("Metformin"[Mesh] OR metformin[Title/Abstract]) AND ("Cardiovascular Diseases"[Mesh] OR cardiovascular outcomes[Title/Abstract] OR cardiovascular events[Title/Abstract]) AND ("Diabetes Mellitus, Type 2"[Mesh] OR type 2 diabetes[Title/Abstract]) AND "randomized controlled trial"[Publication Type]`

### Screening decisions: live PubMed (real)
| PMID | Year | Decision | Failed rule / missing detail | Reason |
|---|---|---|---|---|
| [36152639](https://pubmed.ncbi.nlm.nih.gov/36152639/) | 2022 | Exclude | Tested treatment matches question | Evaluates tirzepatide vs insulin glargine on kidney outcomes, not metformin or cardiovascular outcomes. |
| [36129997](https://pubmed.ncbi.nlm.nih.gov/36129997/) | 2022 | Exclude | Tested treatment matches question | Metformin was background therapy; other glucose-lowering drugs were randomised. |
| [38344820](https://pubmed.ncbi.nlm.nih.gov/38344820/) | 2024 | Exclude | Tested treatment matches question | Metformin was only background therapy; participants were randomised to other medications. |
| [26377054](https://pubmed.ncbi.nlm.nih.gov/26377054/) | 2015 | Exclude | Population matches question | Individuals at high risk of diabetes, not adults with established type 2 diabetes. |
| [41311237](https://pubmed.ncbi.nlm.nih.gov/41311237/) | 2026 | **Include** | | Meets all screening rules. |
| [38541121](https://pubmed.ncbi.nlm.nih.gov/38541121/) | 2024 | Exclude | Tested treatment matches question | Investigates liraglutide, empagliflozin and their combination, not metformin. |
| [34489860](https://pubmed.ncbi.nlm.nih.gov/34489860/) | 2021 | Exclude | Tested treatment matches question | Investigates vitamin D supplementation, not metformin, as the randomised intervention. |
| [42815506](https://pubmed.ncbi.nlm.nih.gov/42815506/) | 2026 | Exclude | Tested treatment matches question | Evaluates orforglipron vs insulin glargine, not metformin. |
| [42396722](https://pubmed.ncbi.nlm.nih.gov/42396722/) | 2026 | **Include** | | Meets all screening rules. |
| [37436962](https://pubmed.ncbi.nlm.nih.gov/37436962/) | 2023 | Exclude | Population matches question | Prediabetes population; biomarker outcomes rather than cardiovascular outcomes. |

The synthetic records were screened in the same run: SYN001, SYN002 and SYN008 Include; SYN003 Needs review (total sample size); SYN004 (2014), SYN005 (animals), SYN006 (exactly 50) and SYN007 (not randomised) Exclude.

### Evidence table: synthetic fixtures (fictional)
| ID | Population | Intervention / comparator | Sample size | Outcome | Result as reported |
|---|---|---|---|---|---|
| SYN001 | 240 adults aged 40 to 75 years with type 2 diabetes | Metformin vs placebo | 240 participants | Composite of cardiovascular death, myocardial infarction and stroke at 18 months | 12/120 vs 20/120 events, metformin vs placebo |
| SYN008 | 160 adults with type 2 diabetes | Metformin vs placebo | 160 participants | Myocardial infarction or stroke at 12 months | 6/80 vs 7/80 events, metformin vs placebo |
| SYN002 | 320 adults with type 2 diabetes | Metformin vs placebo | 320 participants | Cardiovascular death, myocardial infarction or stroke during 18 months | 24/160 vs 16/160 events, metformin vs placebo |

### Evidence table: live PubMed (real)
| ID | Population | Intervention / comparator | Sample size | Outcome | Result as reported |
|---|---|---|---|---|---|
| PMID:41311237 | 2072 patients with T2D since <4 years and without major cardiovascular or renal disease | Dapagliflozin 10 mg/day vs metformin at individualized dose | 2072 patients | Composite primary endpoint of time to first event of MACE, microvascular complications, or all-cause death | Preliminary event rate of primary composite endpoint was 11.7/100 patient-years in the whole study population in blinded interim analyses at mean follow-up of 19.0 months |
| PMID:42396722 | 60 participants with newly diagnosed type 2 diabetes mellitus | Metformin 500 mg twice daily (n=19) vs dapagliflozin 10 mg once daily (n=20) vs combination (n=21) | 60 participants | Change in reactive hyperaemia index and carotid intima-media thickness at 12 weeks | RHI did not differ significantly between groups; dapagliflozin produced significantly greater CIMT reduction versus metformin (-0.058 mm; 95% CI -0.106 to -0.010; p=0.018) |

### Plain-language synthesis
**Synthetic fixtures (fictional):** Synthetic studies evaluating metformin versus placebo reported mixed findings regarding cardiovascular composite events at 12 to 18 months [SYN001, SYN008, SYN002]. One study noted 12 events with metformin versus 20 with placebo [SYN001], another reported 6 versus 7 events [SYN008], and a third reported 24 versus 16 events [SYN002]. None of these synthetic abstracts provided confidence intervals, p values, or baseline cardiovascular risk details.

**Live PubMed (real):** Recent PubMed trials comparing metformin with dapagliflozin in early type 2 diabetes report varying vascular and clinical outcomes [PMID:41311237, PMID:42396722]. One trial found that dapagliflozin produced a significantly greater reduction in carotid intima-media thickness compared with metformin (difference -0.058 mm; 95% CI -0.106 to -0.010; p=0.018), with no significant difference in reactive hyperaemia index [PMID:42396722]. Another register-based interim analysis reported low rates of major adverse cardiovascular events (0.6/100 patient-years) alongside higher rates of microvascular complications [PMID:41311237].

### Limitations and missing evidence
- Small sample sizes in several trials, short follow-up durations, missing confidence intervals or p values in the synthetic sources, and lack of proven causation.
- **Author note (not in the app report):** PMID:42396722 (60 participants) measures surrogate markers (reactive hyperaemia index, carotid intima-media thickness) rather than cardiovascular clinical events, so it should have been Excluded under the outcome rule. It was Included because the LLM judged the outcome as matching. PMID:41311237 uses metformin as a comparator arm, and its numbers come from a blinded interim analysis.
- In both Included papers metformin is a comparator, not the placebo-controlled intervention.
- This run differs from an earlier Q3 run on 2026-12-09, which Included no real trials. Live search results and LLM judgements vary between runs.
- Confirmed against the PubMed abstract (docs/screenshots/18_citation_check_3.png).

Screenshot: `docs/screenshots/05_q3_report.png`