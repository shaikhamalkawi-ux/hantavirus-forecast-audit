# Surveillance Forecast Audit Toolkit

Companion paper: **Annual-total and monthly-allocation errors and ranking sensitivity in hantavirus-related surveillance forecasts**. Ghassan Malkawi, Ahmed Elsayed, Nazihah Ahmad, and Yan Liang.

## Use the toolkit

- [Open the Ghassan Malkawi toolkit](https://shaikhamalkawi-ux.github.io/hantavirus-forecast-audit/Ghassan_Malkawi/)
- [Historical Forecast Audit](https://shaikhamalkawi-ux.github.io/hantavirus-forecast-audit/Ghassan_Malkawi/Historical_Forecast_Audit.html): historical counts, window selection, annual and monthly-allocation loss, opportunity and selection shortfall.
- [Forecast Ranking Sensitivity](https://shaikhamalkawi-ux.github.io/hantavirus-forecast-audit/Ghassan_Malkawi/Forecast_Ranking_Sensitivity.html): two fixed forecasts, error decomposition, unrestricted and temporal-constrained integer loss/reversal thresholds, changed-total bounds and witnesses.
- [Download both offline applications, templates, examples and verification scripts](app/Forecast_Audit_Toolkit_R33.zip). Extract and open START_HERE.html. All calculations run locally. See the [current user guide](app/README.md).

The temporal module uses a user-specified maximum range (1–11 months) and direction, with each original case reassigned once, no recipient cap, no relaying and no wraparound. It reports the minimum original-case reassignment count and the cost of its witness, not a general minimum-distance solver. These are conditional retrospective diagnostics, not estimates of actual reporting errors or prospective selection guarantees.

## Public verification

The offline ZIP contains runnable Python checks and an optional browser regression test for the licensed Finland 2024 example. The corrected test checks the exact June-to-July three-case witness under next-month-only reassignment and rejects deliberate errors in all three displayed witness fields. All 135 protected comparisons, Excel/CSV imports and temporal JSON export were rechecked in offline Chromium. The public tests do not constitute a full empirical replay. Direct external HTTP and local file:// navigation were unavailable in the managed test environment; the Pages deployment of the preceding identical HTML applications was confirmed by GitHub Actions. No independent usability or clinical evaluation was performed.

The previous scientific snapshot remains available at [the immutable parent commit](https://github.com/shaikhamalkawi-ux/hantavirus-forecast-audit/tree/f77a02517d3099897a95d542a11b43bb41075123). The current update changes documentation and verification only; computational engines and application HTML are byte-identical to that parent.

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

| Contribution | Public file |
|---|---|
| Component-wise count-deviance decomposition; chronological selection | [r2_components.py](models/r2_components.py) |
| Poisson trend/calendar profile MLE | [r2_glm_frozen.py](models/r2_glm_frozen.py) |
| Opportunity and selection shortfall identities | [r5_opportunity.py](models/r5_opportunity.py) |
| Conditional historical product/joint envelope, guard and minimax | [r8_envelope.py](models/r8_envelope.py) |
| Temporal hierarchy, OLS/WLS structural reconciliation | [r13_reconciliation.py](models/r13_reconciliation.py) |
| Fixed averages, Jensen/factorization checks, NB2 comparator | [r15_references.py](models/r15_references.py) |
| Inner-selection single-fold deletion diagnostic | [r16_selection.py](models/r16_selection.py) |
| Nine fixed component-pair comparisons, weighting sensitivity and deterministic rounding intervals | [r23_comparison.py](models/r23_comparison.py) |
| Continuous/integer movement bounds and first strict-preference invalidation budget | [ranking_bounds.py](math/ranking_bounds.py) |
| Independent linear-programming/exhaustive mathematical checks | [verify_ranking_bounds.py](math/verify_ranking_bounds.py) |
| Expected contrast identities, integer endpoints and boundary cases | [verify_r26_toy.py](math/verify_r26_toy.py) |
| Fixed-forecast comparison and movement thresholds | [robustness.py](math/robustness.py) |
| Original-case reassignment with range and direction constraints | [temporal.py](math/temporal.py) |

The extracted code modules accept caller-supplied data; they are not the full archive-dependent scripts. The previously documented synthetic checks and source provenance remain available in the immutable parent snapshot.

## Source boundaries and withheld material

- China: all source data, including the Chinese example table and embedded source observations, excluded by owner instruction.
- Korea: the official KDCA monthly disease statistics catalog entry [15053804](https://www.data.go.kr/data/15053804/fileData.do) ([machine-readable metadata](https://www.data.go.kr/catalog/15053804/fileData.json)) identifies KOGL Type 4 (attribution, noncommercial use, no modification). The archived report-specific terms and permission for redistribution of the normalized historical matrix have not been established; Korean data are not included. The [KDCA portal](https://dportal.kdca.go.kr/pot/is/bassDissStatsContent.do) provides the official source route. No alternative source vintage is substituted.
- The protected archive retains the exact original scripts and full data/figure/prediction dependencies. This public subset is not a full empirical replay or a manuscript release. No private archive, practitioner workbook with real data, author correspondence, source-identification credentials, or third-party software copies are published here. No new open-source licence is asserted.

