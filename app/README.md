# Surveillance Forecast Audit Toolkit

Companion research paper: **Annual-total and monthly-allocation errors and ranking sensitivity in hantavirus-related surveillance forecasts**. Ghassan Malkawi, Ahmed Elsayed, Nazihah Ahmad, and Yan Liang.

Open the [online toolkit](https://shaikhamalkawi-ux.github.io/hantavirus-forecast-audit/Ghassan_Malkawi/) or download and extract the offline ZIP, then open `START_HERE.html` in a modern browser (Chrome or Edge recommended). Both tools run calculations locally; no account or data upload to a server is required.

- **Historical Forecast Audit:** `window/surveillance_forecast_audit.html`. Uses historical counts to compare shared and separate windows, annual and monthly-allocation losses, hindsight opportunity and selection shortfalls. Includes a blank Excel template and a Finnish historical example.
- **Forecast Ranking Sensitivity:** `pair/forecast_comparison_audit.html`. Uses twelve nonnegative integer observations and two positive fixed mean forecasts. Computes annual and monthly-allocation losses, unrestricted integer loss/reversal thresholds, changed-total bounds, and one-step original-case reassignment under a selectable maximum month distance (1–11) and direction (both, later, earlier). It reports donor–destination witnesses, alternative monthly counts and the case-month cost of the selected witness, not a general minimum-distance solver. The temporal module permits no wraparound, no relaying and no recipient capacity constraint. A forecast pair alone does not identify library opportunity. Blank Excel/CSV templates, a real worked example and local result exports are included.

## Worked example and checks

Click **Load Finland 2024 example** in Application 2. Expected observed total: 586; both forecast totals: about 1179.67; common annual loss: 367.32. B (Shared) total loss is 389.85 versus A (Separate) 391.65; original contrast approximately −1.80139. Reversal requires two cases without a range constraint; three for adjacent months in both directions or next-month only; four for previous-month only; two for radius two in both directions. With radius 1 and later-only direction, the witness moves three original cases from June to July.

Python checks (run from the extracted toolkit):

```sh
python -m pip install numpy scipy mpmath==1.3.0
python pair/verify_example.py
python pair/verify_temporal_example.py
```

For an optional browser regression check, install `playwright==1.57.0` and Chromium (`python -m playwright install chromium`), then run `python pair/verify_temporal_browser.py`. If using an existing Chromium executable, set the environment variable `CHROMIUM_PATH` to its path. The test checks the exact example threshold and rendered donor, destination and count; it deliberately changes each field to verify that incorrect witnesses are rejected. The example uses the decimal forecasts in the licensed CSV; the protected scientific analysis uses exact rational means. These checks do not reproduce the full study.

## Data attribution and scope

Finnish Institute for Health and Welfare (THL), National Infectious Diseases Register, Puumala-virus reporting group 1600, [source](https://sampo.thl.fi/pivot/prod/en/ttr/cases/fact_ttr_cases), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source updated 9 December 2026; extracted 10 December 2026. Monthly integer counts retained, named months converted to integers and annual summary rows removed. Example forecasts were calculated by the study's window estimators. The data licence applies to the Finnish source data; no additional code licence is granted here. No restricted Chinese or Korean source files, private empirical ledgers or manuscript files are included. The full empirical replay requires authorized source-specific inputs.

All bounds are hypothetical fixed-forecast sensitivities, not confidence intervals, actual reporting-error probabilities, delay estimates, prospective selection guarantees or clinical recommendations. Use authorized aggregate data only; do not enter individual patient records. Higher-precision verification is required for unresolved numerical boundaries. Automated offline Chromium checks matched all 135 protected temporal comparisons and verified Excel/CSV imports, exact example witness and temporal JSON export; direct `file://` navigation was blocked in the managed testing environment. No independent usability or clinical evaluation was performed. Historical releases remain available through the repository's immutable commits.
