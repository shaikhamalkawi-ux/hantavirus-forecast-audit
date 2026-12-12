# Hantavirus surveillance — open data

This repository currently contains only the openly licensed Finnish aggregate monthly surveillance data. It does not contain Chinese data, individual case records, or unpublished research results. Other datasets and research code are not included until the relevant release permissions are established.

## Finland: Puumala virus

File: `data/finland/THL_Puumala_Finland_Monthly_1995_2025.csv`

Source: Finnish Institute for Health and Welfare (THL), Finnish National Infectious Diseases Register, statistical database — cases, [official data cube](https://sampo.thl.fi/pivot/prod/en/ttr/cases/fact_ttr_cases). Reporting group: Puumala-virus (code 1600); whole Finland, all ages, all sexes. Data updated 9 December 2026; extracted 10 December 2026. The file contains 372 monthly aggregate counts, January 1995 through December 2025.

Attribution: © The National Institute for Health and Welfare (THL) 2026. Data licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Changes from official export: removed explicitly labelled annual total rows, converted named months to integer months, and retained original integer case counts in a three-column UTF-8 CSV. No imputation. The detailed reporting-date convention and case-inclusion rules are not established by the cube's technical metadata.

The CC BY 4.0 licence applies to the Finnish source dataset; no licence for unpublished research code is granted here. No epidemiological model validation is implied.

## Original export and reconciliation

The original THL export is preserved in [`data/finland/fact_ttr_cases_original.csv`](data/finland/fact_ttr_cases_original.csv) (15,853 bytes; SHA-256 `f0e8738c767f47c689fdffb67e435ad65a072ee46434fb8a6cc859398f534bea`, recorded by the source archive). It contains 372 calendar-month rows and 31 explicit annual total rows. All 31 annual totals reconcile exactly to the monthly rows, and the normalized CSV is an exact content match to the normalization of those rows. The total over the 372 monthly rows is 45,763 aggregate notifications. The original export has not been recoded; its saved filename differs from the browser download name. Both data files use the same THL attribution and CC BY 4.0 terms stated above.
