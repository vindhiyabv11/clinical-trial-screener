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
| PMID | Year | Title | Decision | Failed rule / missing detail | Reason |
|---|---|---|---|---|---|
| [36129997](https://pubmed.ncbi.nlm.nih.gov/36129997/) | 2022 | Glycemia Reduction in Type 2 Diabetes - Microvascular and Cardiovascular Outcomes. | Exclude | Tested treatment matches question | The trial tested four glucose-lowering medications added to metformin rather than evaluating metformin itself. |
| [36152639](https://pubmed.ncbi.nlm.nih.gov/36152639/) | 2022 | Effects of tirzepatide versus insulin glargine on kidney outcomes in type 2 diabetes in the SURPASS-4 trial: p... | Exclude | Tested treatment matches question | The trial evaluates tirzepatide versus insulin glargine and reports kidney outcomes rather than testing metformin and cardiovascular outcomes. |
| [38344820](https://pubmed.ncbi.nlm.nih.gov/38344820/) | 2024 | Cardiovascular Outcomes in GRADE (Glycemia Reduction Approaches in Type 2 Diabetes: A Comparative Effectivenes... | Exclude | Tested treatment matches question | Metformin was used only as baseline therapy while other drugs were randomised. |
| [26377054](https://pubmed.ncbi.nlm.nih.gov/26377054/) | 2015 | Long-term effects of lifestyle intervention or metformin on diabetes development and microvascular complicatio... | Exclude | Population matches question | The study population consists of participants at high risk of developing diabetes rather than adults with type 2 diabetes. |
| [38541121](https://pubmed.ncbi.nlm.nih.gov/38541121/) | 2024 | Effects of Liraglutide, Empagliflozin and Their Combination on Left Atrial Strain and Arterial Function. | Exclude | Tested treatment matches question | The trial investigates liraglutide and empagliflozin rather than metformin, focusing on echocardiographic strain measures rather than cardiovascular clinical outcomes. |
| [39004031](https://pubmed.ncbi.nlm.nih.gov/39004031/) | 2024 | Effects of ginseng berry saponins from panax ginseng on glucose metabolism of patients with prediabetes: A ran... | Exclude | Population matches question | The study population has prediabetes instead of type 2 diabetes, evaluates ginseng berry saponins rather than metformin, and does not report cardiovascular clinical outcomes. |
| [34489860](https://pubmed.ncbi.nlm.nih.gov/34489860/) | 2021 | The Effects of Vitamin D Supplementation on Metabolic and Oxidative Stress Markers in Patients With Type 2 Dia... | Exclude | Tested treatment matches question | The trial investigates vitamin D supplementation rather than metformin, and reports metabolic and oxidative stress markers rather than cardiovascular clinical outcomes. |
| [33082245](https://pubmed.ncbi.nlm.nih.gov/33082245/) | 2020 | Effect of Dapagliflozin in DAPA-HF According to Background Glucose-Lowering Therapy. | Exclude | Tested treatment matches question | The randomised treatment evaluated is dapagliflozin, not metformin. |
| [37436962](https://pubmed.ncbi.nlm.nih.gov/37436962/) | 2023 | LEAP2 is associated with cardiometabolic markers but is unchanged by antidiabetic treatment in people with pre... | Exclude | Population matches question | The study population consists of individuals with prediabetes, and the main outcomes are related to LEAP2 levels and cardiometabolic markers. |
| [35219331](https://pubmed.ncbi.nlm.nih.gov/35219331/) | 2022 | The effect of empagliflozin on growth differentiation factor 15 in patients with heart failure: a randomized c... | Exclude | Population matches question | The study investigates empagliflozin in patients with heart failure rather than metformin in adults with type 2 diabetes, and reports biomarker outcomes. |

The synthetic records were screened in the same run: SYN001, SYN002 and SYN008 Include; SYN003 Needs review (total sample size); SYN004 (2014), SYN005 (animals), SYN006 (exactly 50) and SYN007 (not randomised) Exclude.

### Evidence table: synthetic fixtures (fictional)
| ID | Population | Intervention / comparator | Sample size | Outcome | Result as reported |
|---|---|---|---|---|---|
| SYN001 | 240 adults aged 40 to 75 years with type 2 diabetes | metformin vs placebo | 240 | composite of cardiovascular death, myocardial infarction and stroke | 12/120 vs 20/120 events, metformin vs comparator |
| SYN008 | 160 adults with type 2 diabetes | metformin vs placebo | 160 | myocardial infarction or stroke | 6/80 vs 7/80 events, metformin vs comparator |
| SYN002 | 320 adults with type 2 diabetes | metformin vs placebo | 320 | cardiovascular death, myocardial infarction or stroke | 24/160 vs 16/160 events, metformin vs comparator |

### Evidence table: live PubMed (real)
No eligible studies.

### Plain-language synthesis
**Synthetic fixtures (fictional):** Findings are mixed across the synthetic trials investigating cardiovascular events in adults with type 2 diabetes receiving metformin versus placebo [SYN001, SYN008, SYN002]. One trial reported fewer composite events with metformin [SYN001], another reported similar event rates [SYN008], and a third reported more events with metformin [SYN002]. None of the sources report confidence intervals or p values.

**Live PubMed (real):** No eligible studies.

### Limitations and missing evidence
- Lack of real PubMed studies provided in the sources, absence of p values and confidence intervals in the synthetic literature, and lack of baseline risk details.
- **Author note (not in the app report):** No real paper qualified because none tested metformin as the randomised treatment in adults with type 2 diabetes with cardiovascular outcomes. Most used metformin only as background therapy, enrolled prediabetes or heart-failure populations, or reported biomarker outcomes.
- An earlier Q3 run on the same date Included PMID:42396722, which reports only surrogate outcomes (a false Include, confirmed in `docs/screenshots/18_citation_check_3.png`). Live search results and LLM judgements vary between runs.

Screenshot: `docs/screenshots/05_q3_report.png`

