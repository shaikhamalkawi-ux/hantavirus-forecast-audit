# Hantavirus surveillance forecast audit — public code and permitted data

This repository contains selected data-free implementations and source-attributed Finnish and Swedish aggregate monthly surveillance data. It does not contain Chinese source observations, embedded published Chinese tables, individual case records, or private empirical output ledgers. It is a public subset of the controlled research archive, not a complete empirical reproduction package. No open-source licence for the research code has been granted; source-data terms are listed separately.

## Finland: Puumala virus

File: `data/finland/THL_Puumala_Finland_Monthly_1995_2025.csv`

Source: Finnish Institute for Health and Welfare (THL), Finnish National Infectious Diseases Register, statistical database — cases, [official data cube](https://sampo.thl.fi/pivot/prod/en/ttr/cases/fact_ttr_cases). Reporting group: Puumala-virus (code 1600); whole Finland, all ages, all sexes. Data updated 9 December 2026; extracted 10 December 2026. The file contains 372 monthly aggregate counts, January 1995 through December 2025.

Attribution: © The National Institute for Health and Welfare (THL) 2026. Data licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Changes from official export: removed explicitly labelled annual total rows, converted named months to integer months, and retained original integer case counts in a three-column UTF-8 CSV. No imputation. The detailed reporting-date convention and case-inclusion rules are not established by the cube's technical metadata.

The CC BY 4.0 licence applies to the Finnish source dataset; no licence for unpublished research code is granted here. No epidemiological model validation is implied.

## Original export and reconciliation

The original THL export is preserved in [`data/finland/fact_ttr_cases_original.csv`](data/finland/fact_ttr_cases_original.csv) (15,853 bytes; SHA-256 `f0e8738c767f47c689fdffb67e435ad65a072ee46434fb8a6cc859398f534bea`, recorded by the source archive). It contains 372 calendar-month rows and 31 explicit annual total rows. All 31 annual totals reconcile exactly to the monthly rows, and the normalized CSV is an exact content match to the normalization of those rows. The total over the 372 monthly rows is 45,763 aggregate notifications. The original export has not been recoded; its saved filename differs from the browser download name. Both data files use the same THL attribution and CC BY 4.0 terms stated above.

## Sweden: nephropathia epidemica (NE)

See [source documentation](data/sweden/README.md) and [monthly aggregate counts](data/sweden/Sweden_monthly_matrix.csv). Official Sminet table SorkMan (2010–2025) identifies the statistics as copyright-free (Copyright: Nej). The source, vintage and three dash-zero cells are documented. The 2012 source discrepancy is retained, not silently corrected.

## Research code and contribution map

| Contribution | Public file | Source relationship |
|---|---|---|
| Component-wise count-deviance decomposition; chronological selection | [r2_components.py](models/r2_components.py) | Data-free extraction of archived R2 functions |
| Poisson trend/calendar profile MLE | [r2_glm_frozen.py](models/r2_glm_frozen.py) | Exact archived source |
| Opportunity and selection shortfall identities | [r5_opportunity.py](models/r5_opportunity.py) | Data-free R5 extraction |
| Conditional historical product/joint envelope, guard and minimax | [r8_envelope.py](models/r8_envelope.py) | Data-free R8 extraction |
| Temporal hierarchy, OLS/WLS structural reconciliation | [r13_reconciliation.py](models/r13_reconciliation.py) | Data-free R13 functions and reconciliation wrapper |
| Fixed averages, Jensen/factorization checks, NB2 comparator | [r15_references.py](models/r15_references.py) | Data-free R15 functions |
| Inner-selection single-fold deletion diagnostic | [r16_selection.py](models/r16_selection.py) | Data-free R16 functions |
| Nine fixed component-pair comparisons, weighting sensitivity and deterministic rounding intervals | [r23_comparison.py](models/r23_comparison.py) | Data-free R23 adaptation; source-specific observations removed |
| Continuous/integer movement bounds and first strict-preference invalidation budget | [ranking_bounds.py](math/ranking_bounds.py) | Exact archived source |
| Independent linear-programming/exhaustive mathematical checks | [verify_ranking_bounds.py](math/verify_ranking_bounds.py) | Exact archived source |
| Expected contrast identities, integer endpoints and boundary cases | [verify_r26_toy.py](math/verify_r26_toy.py) | Synthetic-only R26 extraction |

The extracted modules use the archived mathematical calculations, with imports, function wrappers and outputs adapted to accept caller-supplied inputs. They are not byte-identical copies of the full archive-dependent scripts. The first invalidation budget is not necessarily an exact tie; a minimum feasible budget can already be adverse. Integer thresholds must not be inferred from continuous interpolation. Historical envelopes are conditional deterministic scenarios, not probability guarantees. No universal forecasting superiority is claimed.

### Running the synthetic checks

Install the pinned dependencies in `requirements.txt` (the exact archived smoke dependencies are separately in `requirements-smoke.txt`).
```sh
python models/r2_components.py
python models/r8_envelope.py
python math/verify_ranking_bounds.py
python math/verify_r26_toy.py
```

Local tests executed 12 December 2026 on the released source/extracted modules: R2 1,000 synthetic trials and 5 boundary checks; maximum decomposition residual 1.55e-11; independent GLM forecast agreement 1.13e-10 relative error (generic optimizer reported precision loss, not convergence). R8 2,500 generated panels / 5,000 bound checks; maximum direct error 3.70e-13. Movement-bound verifier 100 continuous LP, 50 integer exhaustive, 50 continuous threshold LP and 10 edge cases; PASS. R26 300 expected-contrast tests and 250 integer endpoint tests; maximum expected-contrast residual 2.56e-13, integer endpoint error 0. These are synthetic mathematical checks, not a new empirical replay or a remote CI run.

## Source boundaries and withheld material

- China: all source data, including the Chinese example table and embedded source observations, excluded by owner instruction.
- Korea: the official KDCA monthly disease statistics catalog entry [15053804](https://www.data.go.kr/data/15053804/fileData.do) ([machine-readable metadata](https://www.data.go.kr/catalog/15053804/fileData.json)) identifies KOGL Type 4 (attribution, noncommercial use, no modification). The archived report-specific terms and permission for redistribution of the normalized historical matrix have not been established; Korean data are not included. The [KDCA portal](https://dportal.kdca.go.kr/pot/is/bassDissStatsContent.do) provides the official source route. No alternative source vintage is substituted.
- The protected archive retains the exact original scripts and full data/figure/prediction dependencies. This public subset is not a full empirical replay or a manuscript release. The underlying scientific baseline is unchanged. No private archive, practitioner workbook with real data, author correspondence, source-identification credentials, or third-party software copies are published here. No new open-source licence is asserted.

## Offline practitioner applications — R30

Download [both tools and their examples as one ZIP](app/forecast_audit_tools_R30.zip), extract, and open START_HERE.html. These are distinct research diagnostics:

- [Window-library audit (R1)](app/surveillance_forecast_audit.html): historical counts, shared/separate window selection, component losses and hindsight library opportunity. The original R1 file is unchanged.
- [Fixed-forecast comparison (R3)](app/forecast_comparison_audit.html): twelve observed counts and two fixed forecasts, annual/allocation loss components, exact conditional movement bounds, integer loss/reversal thresholds and a witness. Includes the licensed Finnish 2024 example, Excel/CSV templates and local import/export. The pair alone cannot identify library opportunity.

See [application instructions](app/README.md) and the [data-free Python reference engine](math/robustness.py). The ZIP also includes a runnable Finnish example check. Browser and Python results were compared on 32 private test cases; only the licensed Finnish example and blank templates are released here. This does not provide the restricted-data full-study replay. No Chinese or Korean source records or private empirical ledgers were added. Direct file:// launch is not independently verified in the managed browser; the HTML, local input and output actions were tested in Chromium. No independent usability or clinical evaluation was performed.

## Browser toolkit — Ghassan Malkawi et al.

GitHub Pages entry points (require an active Pages deployment):

- [Surveillance Forecast Audit Toolkit](https://shaikhamalkawi-ux.github.io/hantavirus-forecast-audit/Ghassan_Malkawi/)
- [Historical Forecast Audit — Ghassan Malkawi](https://shaikhamalkawi-ux.github.io/hantavirus-forecast-audit/Ghassan_Malkawi/Historical_Forecast_Audit.html)
- [Forecast Ranking Sensitivity — Ghassan Malkawi](https://shaikhamalkawi-ux.github.io/hantavirus-forecast-audit/Ghassan_Malkawi/Forecast_Ranking_Sensitivity.html)
- [Offline toolkit ZIP](https://shaikhamalkawi-ux.github.io/hantavirus-forecast-audit/Ghassan_Malkawi/Forecast_Audit_Toolkit_R30.zip)

The author-named directory serves byte-identical copies of the R30 public applications and toolkit ZIP; the original repository paths and fixed scientific snapshot remain available. Calculations remain local to the browser.

### Companion research paper

Annual-total and monthly-allocation errors and ranking sensitivity in hantavirus-related surveillance forecasts. Ghassan Malkawi, Ahmed Elsayed, Nazihah Ahmad, and Yan Liang.

The current browser interfaces display the paper title and authors. [Download the matching offline toolkit](app/Forecast_Audit_Toolkit_R30_PaperTitle.zip). This is a display-only update; the frozen R30 scientific snapshot and original ZIP remain unchanged.

## R32: temporal-constrained ranking sensitivity

Application 2 now adds one-step reassignment of original notifications under a selectable range (1–11 months) and direction. It retains the unrestricted diagnostics. The historical-window application is unchanged. [Download the current R32 offline toolkit](app/Forecast_Audit_Toolkit_R32.zip), [user guide](app/README_R32.md), [temporal reference engine](math/temporal.py). The example is licensed Finnish aggregate data; no restricted Chinese or Korean observations, full empirical ledgers or manuscript files have been added. Earlier R30 files and immutable snapshots remain accessible. The new module reports count thresholds and the distance of the returned witness, not a general minimum-distance solver. It does not establish actual reporting-error mechanisms.
