# Technical methods and validation

[Return to project README](../README.md)

## Research hypotheses


- **H1 (inflation alignment):** Monthly economic attention tends to move with Turkish headline inflation. The null reference is no special alignment of the two time series; the observed rank correlation is compared with their circularly shifted alignments.
- **H2 (election timing):** Economic topic visibility differs between the 13 days before the first election round and the 13 days after the second. The null reference is no special placement of these windows in the observed year.

- **H3 (forecasting extension):** A lagged linear regression predicts the next day's measured national economic visibility better than simple historical forecasts. Evaluation is predictive, not a significance test.

These hypotheses organize the exploratory analysis; they were formulated during the project, not preregistered. The tests below use reference distributions that retain temporal ordering. Neither election timing nor social media exposure was randomly assigned.

## Data and validity

| Source | Role | Period |
|---|---|---|
| [#Seçim2023, Harvard Dataverse V8](https://doi.org/10.7910/DVN/QJA1ZW) | Primary dataset: nationwide Türkiye and Istanbul trend lists | July 2022–June 2023 |
| [World Bank Global Database of Inflation](https://www.worldbank.org/en/brief/2025/05/04/inflation-database) | Headline and food CPI, Angola and Türkiye | July 2021–June 2023 (prior year supplies YoY denominators) |
| [OSCE/ODIHR election report](https://odihr.osce.org/odihr/elections/turkiye/553966) | Dates of the election rounds | May 14 & 28, 2023 |

All data sources, original file IDs, extracted variables and SHA-256 hashes are in [data/SOURCES.md](../data/SOURCES.md) and [data/source_files.csv](../data/source_files.csv). I intentionally avoid raw tweets or user-level data. Original #Seçim2023 public trend archives are included so the calculations can be reproduced.

### Methods

1. **Data cleaning:** Read 24 gzip JSON lines archives. Parse `as_of` as UTC and convert to UTC+3; filter to the 365 local dates, deduplicate per region and exact timestamp, exclude empty snapshots. 2 empty snapshots were removed. There were no duplicate snapshot timestamps. All days in both regions met the working coverage threshold (≥60 snapshots). 56.2% of slot-level tweet volume was missing, so I do not treat absent volumes as zero or sum them.
2. **Transparent text classification:** Normalize Turkish characters, case, spaces and hashtags using Unicode; match auditable keyword patterns in [analysis/topics.py](topics.py). Broad = union of Prices (including generic price/pay hikes), Income/employment, Currency, Housing. Education and explicit Election markers are tracked separately. Strict = explicit inflation, cost or specific price-related wording. Overlapping categories are not double-counted in the broad total. Known ambiguous television-program, crypto and promotional matches are excluded. This is surface-form classification; it cannot capture context, satire or implied topics.
3. **Normalization:** Daily share = 100 × matched appearances / all observed slots. Equal-weight daily shares within each month. Recalculate using the first ten returned entries (not assumed to be a verified popularity ranking), the share of distinct literal topic names per day and a broad measure excluding all currency-coded slots. The last measure is exactly (broad match count − currency match count) / total slots × 100 because currency is part of the broad union; any overlap is excluded conservatively. This tests whether context-ambiguous currency names dominate the result. Repeated names in separate snapshots are separate visibility opportunities (not independent opinions).
4. **Economic context:** For each CPI series, MoM = 100 × (CPI_t / CPI_{t−1} − 1); YoY = 100 × (CPI_t / CPI_{t−12} − 1); rebased index = 100 × CPI_t / CPI_Jun22. Fixed-budget buying power = nominal amount × 100 / rebased price index. These use national CPI baskets, which do not represent any particular person's budget.
5. **Exploratory inference:** Join 12 monthly attention values with corresponding Turkish inflation rates. Compute Spearman rank correlation, then repeat while omitting each month to show sensitivity. Compare Istanbul minus national daily shares on the 365 common dates; circular moving-block bootstrap (2,000 draws, 7-day blocks, random seed 210) to preserve short-range dependence approximately. The interval is descriptive, not population-level inference. Election windows have 13/15/13 days; no intervention or causal interpretation.

### Checking the keyword method

The [coding review](../results/coding_review.csv) is an AI-assisted qualitative inspection of 40 matched and 40 unmatched distinct topic names selected with popularity-weighted sampling (seed 210). Of the 40 matched names, 27 contained explicit economic wording and 13 were ambiguous; of the 40 unmatched names, 38 had no explicit wording and 2 were ambiguous. Context-less currency amounts or bare hikes are sometimes ambiguous. It is a development audit, not independently human-labeled validation; the sample was deliberately balanced and cannot estimate the population's recall or overall accuracy. A native Turkish speaker's independent review and tweet context would improve validation.

The [correlation results](../results/correlations.csv) also report leave-one-month-out ranges. National broad versus MoM: −0.573 to −0.155; strict versus MoM: +0.018 to +0.500. With the first ten returned slots, the value is −0.217; using distinct daily names, it is −0.280. With all currency-coded slots excluded, it is −0.196. The broad association remains weak under these different definitions. These checks are more informative than a claim of statistical prediction from just twelve monthly observations.

## Calendar-alignment tests

For H1, rotate the 12 monthly CPI values relative to the attention sequence, preserving their order except at the wraparound. For H2, keep both 13-day windows 28 days apart and rotate the observed daily series across all 365 possible offsets. For each check, count the number of shifted absolute statistics at least as large as the observed absolute statistic, including the original alignment.

| Check | Observed statistic | At least as extreme / all shifts |
|---|---:|---:|
| H1: Broad vs monthly inflation | ρ = −0.245 | 5/12 (41.7%) |
| H1: Strict price vs monthly inflation | ρ = +0.224 | 6/12 (50.0%) |
| H1: Distinct broad names vs monthly inflation | ρ = −0.280 | 4/12 (33.3%) |
| H1: Broad excluding currency vs monthly inflation | ρ = −0.196 | 6/12 (50.0%) |
| H2: Broad post-minus-pre | +1.672 pp | 1/365 (0.27%) |
| H2: Distinct broad post-minus-pre | +1.324 pp | 5/365 (1.37%) |
| H2: Strict-price post-minus-pre | +0.095 pp | 90/365 (24.66%) |
| H2: Broad excluding currency post-minus-pre | +0.543 pp | 43/365 (11.78%) |

**H1 is not supported:** the aligned monthly associations are not unusual compared with shifted alignments. **H2 is descriptively supported for broad vocabulary:** the observed rise (post minus pre) has the largest absolute contrast across the 365 shifted placements, and remains unusual with the distinct-name measure. The strict-price rise is far less distinctive, and the broad contrast becomes considerably smaller and less unusual when all currency matches are excluded. The headline result is therefore sensitive to topic definition, despite being robust to repeated names.

These are conditional randomization-reference fractions, not unconditional p-values: treating all circular shifts as equally plausible would require a uniform relative-phase assumption. Trends, seasonality, selected windows, and the year-end seam can violate that assumption. For this observational single-year project the checks are exploratory, not proof of significance, causation, or generalization. See [alignment checks](../results/alignment_checks.csv) and [implementation](robustness.py).

## Predictive modelling: one-day-ahead national attention

The regression asks whether daily information available at the end of day t−1 can help predict national broad economic trend-slot share on day t. It does not use contemporaneous monthly CPI, target-day trend data, actual election outcomes or future values. I restrict the model to the complete coverage-checked daily calendar in the study year.

- **Features:** previous day's national economic share; mean national share over the previous seven days (t−7 through t−1); previous day's Istanbul economic share; previous day's national explicit election-topic share. All shares are percentages. The target is the same broad measure defined above; the first seven rows cannot be used because they lack a full preceding week.
- **Model:** scikit-learn ordinary least squares (`LinearRegression`) with an intercept and four numerical features. Predicted percentages are clipped to the valid 0–100 range. No hyperparameter search, feature scaling, random split or test-set refitting is used.
- **Chronological split:** July 8, 2022–March 31, 2023 (267 target dates; approximately three quarters of the eligible rows) for fitting. April 1–June 30, 2023 (91 dates) for evaluation. The election-period quarter is held out to examine performance under changing attention. For each test date the fitted model receives only actually observed earlier daily values, so this is one-day-ahead forecasting, not a 91-day forecast generated in March.
- **Baselines:** constant training-period target mean; persistence (yesterday's national share); previous seven-day mean. All use only information available before the predicted day.
- **Metrics:** MAE measures mean absolute prediction error in percentage points; RMSE penalizes large errors more heavily and has the same units; R² compares squared error with the squared deviation from the observed test-set mean (negative values are possible). MAE is the main comparison because it is easy to interpret. Also report errors for April 1–May 13 and May 14–June 30, without refitting, to describe changing conditions.

On the 91 held-out dates, MAE is 0.660 pp for regression versus 0.722 (training mean), 0.724 (persistence) and 0.797 (rolling mean). RMSE is 0.982 pp and R² is 0.205 for regression; the complete scores and period breakdown are in [forecast_metrics.csv](../results/forecast_metrics.csv). The regression improves the full-quarter average but misses some sudden peaks; its MAE is 0.443 pp before the first round and 0.854 pp from the first round onward. Earlier test-period MAE is slightly lower for the constant training mean (0.424 pp). Therefore the improvement is modest and not uniform across time.

The fitted equation uses an intercept of 0.2244 and coefficients of 0.4143 (national yesterday), 0.2591 (national preceding seven-day average), −0.1306 (Istanbul yesterday) and 0.0030 (election yesterday). Because the national and Istanbul measures overlap and the national lag also contributes to the rolling mean, the coefficients are predictive associations, not independent causal effects. The model is deliberately simple, formulated after the earlier exploratory analysis, and the single holdout within an already explored year is not a prospective or independent external validation.

The [forecast.py](forecast.py) script generates the [model metadata](../results/forecast_model.json), [date-level predictions](../results/forecast_predictions.csv), metrics and evaluation figure. Unit tests check the time split, feature construction, absence of future-target leakage, prediction bounds, and agreement with saved metrics.

## Limitations

Social media offers a useful snapshot of which specific named topics appear in the feed, but that information should not substitute for quantitative indicators of the cost of living. The personal motivation is what an Angolan student might want to know about life in Türkiye; the empirical data describe Twitter lists and national consumer prices, not what I personally saw or spent.

The broad vocabulary is incomplete, and economic topics can appear under indirect slogans or names that my rules miss. Low measured visibility therefore cannot establish that the economy was ignored. The source lists represent Twitter's trend-selection system rather than a random sample of people. City and national lists are not independent. The inflation comparison has only 12 non-independent months, and there may be other relevant events and price changes. I do not extrapolate to Angola's online conversation because I have no comparable Angolan trend dataset. The election comparison is an event-timing description, not an estimate of what would have happened without the election.

## References

- Najafi, A., Mugurtay, N., Zouzou, Y., Demirci, E., Demirkiran, S., Karadeniz, H. A., & Varol, O. (2024). First public dataset to study 2023 Turkish general election. *Scientific Reports*, 14, 8794. https://doi.org/10.1038/s41598-024-58006-w
- Najafi et al. (2022). #Secim2023: First Public Dataset for Studying Turkish General Election. Harvard Dataverse, V8. https://doi.org/10.7910/DVN/QJA1ZW
- Ha, J., Kose, M. A., & Ohnsorge, F. (2023). One-Stop Source: A Global Database of Inflation. *Journal of International Money and Finance*, 137, 102896. https://www.worldbank.org/en/brief/2025/05/04/inflation-database
- OSCE/ODIHR (2023). Türkiye general elections final report. https://odihr.osce.org/odihr/elections/turkiye/553966
