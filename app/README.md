# Surveillance forecast audit — two complementary tools

Download the ZIP, extract it, and open `START_HERE.html` in a modern browser (Chrome or Edge recommended). All calculations run locally. No account, server or network request is needed for the calculations.

- **Window-library audit (R1):** `window/surveillance_forecast_audit.html` uses historical counts to estimate forecasts and compare window selection, annual and allocation errors, hindsight library opportunity and selection shortfall. It is the original public application, retained unchanged.
- **Fixed-forecast comparison (R3):** `pair/forecast_comparison_audit.html` uses twelve observations and two already-computed positive mean forecasts for the same target. It separates errors, calculates continuous and integer movement thresholds, shows an alternative allocation, and explores changed-total scenarios. It does not infer library opportunity from a pair.

For the second tool, click **Load Finland 2024 example**. Expected: 586 observed cases; both forecast totals about 1179.67; annual loss 367.32 in both; B (Shared) loss 389.85 versus A (Separate) 391.65. The original contrast is about -1.80139; two cases moved from June to December suffice for strict reversal. The tool also provides downloadable blank XLSX/CSV templates, the real example and result exports.

Data credit: Finnish Institute for Health and Welfare (THL), National Infectious Diseases Register, Puumala-virus reporting group 1600, [source](https://sampo.thl.fi/pivot/prod/en/ttr/cases/fact_ttr_cases), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source updated 9 December 2026; extracted 10 December 2026. Monthly counts retained, month names converted to integers; annual summary rows removed. Example forecasts calculated by the window estimators. No restricted Chinese or Korean source files, private empirical ledgers, or manuscript files are included.

To check the pair example in Python: install `numpy` and `scipy`, then run `python pair/verify_example.py`. The supplied Python engine is data-free; this example does not reproduce the full study. Higher-precision verification is required for unresolved numerical boundaries. The full research replay needs source-specific authorized inputs.

The limits are hypothetical fixed-forecast sensitivity bounds, not confidence intervals, actual reporting-error probabilities, delays, future forecast performance or clinical recommendations. Automated Chromium tests used rendered HTML with `set_content`, local file uploads and downloads; this managed environment blocks navigation to `file://`, so direct double-click launch was not independently verified here. No independent usability or clinical evaluation was performed.
