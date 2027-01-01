# From Angola to Türkiye: Beyond the Digital Narrative

**Joaline Sebastiao · DSA210 Course Project · Sabancı University**

> If I had researched Türkiye on Twitter before moving from Angola, would trending topics have prepared me for the changing cost of living?

The interactive website is in [docs/index.html](docs/index.html). Download and open the HTML locally, or enable GitHub Pages from the `main` branch and `/docs` folder to view it online.

## Why I chose this topic

I come from Angola and study Industrial Engineering in Türkiye. Moving to another country makes knowing the local cost of living especially important. I wanted to use #Seçim2023, rather than only analyzing election results, to understand how much economic information is visible through trending topics and how this compares with real price changes. Angola is my point of reference, not a second social media dataset.

**Research question:** How did the visibility of economic issues on Türkiye's and Istanbul's Twitter trend lists relate to monthly inflation during July 2022–June 2023, and how did headline and food price changes in Türkiye compare with Angola over that period?

### Exploratory hypotheses

- **H1 (inflation alignment):** Monthly economic attention tends to move with Turkish headline inflation. The null reference is no special alignment of the two time series; the observed rank correlation is compared with their circularly shifted alignments.
- **H2 (election timing):** Economic topic visibility differs between the 13 days before the first election round and the 13 days after the second. The null reference is no special placement of these windows in the observed year.

These hypotheses organize the exploratory analysis; they were formulated during the project, not preregistered. The tests below use reference distributions that retain temporal ordering. Neither election timing nor social media exposure was randomly assigned.

## Key results

| | Türkiye | Angola |
|---|---:|---:|
| Headline CPI increase, Jun 2022–Jun 2023 | **38.2%** | **11.2%** |
| Food CPI increase, Jun 2022–Jun 2023 | **53.9%** | **13.2%** |
| Headline purchasing power of 100 fixed local units | 72.4 | 89.9 |
| Food purchasing power of 100 fixed local units | 65.0 | 88.3 |

![Price index comparison](results/price_comparison.png)

**Important distinction:** These are price changes within each country, not absolute price levels. Different national baskets and currencies are involved. The fixed-budget example is an index-based illustration, not my personal expenditure.

- **Online visibility:** 92,549 nonempty trend-list snapshots and 4,512,953 trend slots (Türkiye: 46,247 snapshots / 2,250,768 slots; Istanbul: 46,302 / 2,262,185). Broad economic keywords occupied **0.596%** of national slots on an average observed day, while strict inflation/price keywords occupied **0.086%**. These are counts of explicit matched terms, not the total amount of economic discussion.
- **Attention vs inflation:** in the 12 national monthly observations, the Spearman rank correlation between broad economic visibility and headline month-on-month inflation is **−0.245**. With strict inflation/price words it is **+0.224**. The sign reversal demonstrates that the result depends on topic definition. This does not establish a reliable inflation proxy or a causal relationship.
- **Election windows:** national broad economic visibility was **0.43%** on May 1–13, **0.70%** on May 14–28 and **2.10%** on May 29–June 10. Explicit election signals averaged 1.24%, 1.32%, and 0.03% respectively. A shift in these matched words is visible, but not proof that elections displaced economic discussion.
- **Local vs nationwide:** average daily broad economic share was 0.604% in Istanbul vs 0.596% nationwide. Across 365 matched dates, the difference was **+0.007 percentage points**, with the descriptive 7-day block-bootstrap interval spanning zero (−0.004 to +0.019 pp). This does not mean the underlying populations think alike; the two Twitter trend lists may have substantial overlap.

![Attention compared with inflation](results/attention_alignment.png)

## Data and validity

| Source | Role | Period |
|---|---|---|
| [#Seçim2023, Harvard Dataverse V8](https://doi.org/10.7910/DVN/QJA1ZW) | Primary dataset: nationwide Türkiye and Istanbul trend lists | July 2022–June 2023 |
| [World Bank Global Database of Inflation](https://www.worldbank.org/en/brief/2025/05/04/inflation-database) | Headline and food CPI, Angola and Türkiye | July 2021–June 2023 (prior year supplies YoY denominators) |
| [OSCE/ODIHR election report](https://odihr.osce.org/odihr/elections/turkiye/553966) | Dates of the election rounds | May 14 & 28, 2023 |

All data sources, original file IDs, extracted variables and SHA-256 hashes are in [data/SOURCES.md](data/SOURCES.md) and [data/source_files.csv](data/source_files.csv). I intentionally avoid raw tweets or user-level data. Original #Seçim2023 public trend archives are included so the calculations can be reproduced.

### Methods

1. **Data cleaning:** Read 24 gzip JSON lines archives. Parse `as_of` as UTC and convert to UTC+3; filter to the 365 local dates, deduplicate per region and exact timestamp, exclude empty snapshots. 2 empty snapshots were removed. There were no duplicate snapshot timestamps. All days in both regions met the working coverage threshold (≥60 snapshots). 56.2% of slot-level tweet volume was missing, so I do not treat absent volumes as zero or sum them.
2. **Transparent text classification:** Normalize Turkish characters, case, spaces and hashtags using Unicode; match auditable keyword patterns in [analysis/topics.py](analysis/topics.py). Broad = union of Prices (including generic price/pay hikes), Income/employment, Currency, Housing. Education and explicit Election markers are tracked separately. Strict = explicit inflation, cost or specific price-related wording. Overlapping categories are not double-counted in the broad total. Known ambiguous television-program, crypto and promotional matches are excluded. This is surface-form classification; it cannot capture context, satire or implied topics.
3. **Normalization:** Daily share = 100 × matched appearances / all observed slots. Equal-weight daily shares within each month. Recalculate using the first ten returned entries (not assumed to be a verified popularity ranking) and the share of distinct literal topic names per day to check sensitivity to repeated appearances. Repeated names in separate snapshots are separate visibility opportunities (not independent opinions).
4. **Economic context:** For each CPI series, MoM = 100 × (CPI_t / CPI_{t−1} − 1); YoY = 100 × (CPI_t / CPI_{t−12} − 1); rebased index = 100 × CPI_t / CPI_Jun22. Fixed-budget buying power = nominal amount × 100 / rebased price index. These use national CPI baskets, which do not represent any particular person's budget.
5. **Exploratory inference:** Join 12 monthly attention values with corresponding Turkish inflation rates. Compute Spearman rank correlation, then repeat while omitting each month to show sensitivity. Compare Istanbul minus national daily shares on the 365 common dates; circular moving-block bootstrap (2,000 draws, 7-day blocks, random seed 210) to preserve short-range dependence approximately. The interval is descriptive, not population-level inference. Election windows have 13/15/13 days; no intervention or causal interpretation.

### Checking the keyword method

The [coding review](results/coding_review.csv) is an AI-assisted qualitative inspection of 40 matched and 40 unmatched distinct topic names selected with popularity-weighted sampling (seed 210). Of the 40 matched names, 27 contained explicit economic wording and 13 were ambiguous; of the 40 unmatched names, 38 had no explicit wording and 2 were ambiguous. Context-less currency amounts or bare hikes are sometimes ambiguous. It is a development audit, not independently human-labeled validation; the sample was deliberately balanced and cannot estimate the population's recall or overall accuracy. A native Turkish speaker's independent review and tweet context would improve validation.

The [correlation results](results/correlations.csv) also report leave-one-month-out ranges. National broad versus MoM: −0.573 to −0.155; strict versus MoM: +0.018 to +0.500. With the first ten returned slots, the value is −0.217; using distinct daily names, it is −0.280. The broad negative association is not explained solely by repetition of trend names. These checks are more informative than a claim of statistical prediction from just twelve monthly observations.

## A closer look at the election period

![Economic topic shares before, during and after the election](results/election_attention.png)

| National matched-topic share | May 1–13 | May 14–28 | May 29–Jun 10 |
|---|---:|---:|---:|
| Broad economic (all slots) | 0.425% | 0.702% | 2.098% |
| Broad economic (distinct names/day) | 0.358% | 0.457% | 1.681% |
| Currency | 0.095% | 0.603% | 1.224% |
| Prices / pay hikes | 0.156% | 0.072% | 0.828% |
| Strict inflation/price | 0.068% | 0.000% | 0.163% |

The categories are not mutually exclusive; the broad total is the union, rather than the sum. Currency and general price/pay-hike terms grew much more than strict price terms. For example, after the second round, “Merkez Bankası” (Central Bank) appeared in 206 slots and “#ZamGeldi” (a hike has arrived) appeared in 174; individual currency amounts also ranked among the most repeated matches ([window-level topic examples](results/window_topics.csv)). Because some names lack context, they identify visible vocabulary rather than specific causes or viewpoints.

Counting each literal topic name once per day still shows a post-election rise. This argues against a story driven only by a handful of repeatedly displayed names.

### Calendar-alignment tests

For H1, rotate the 12 monthly CPI values relative to the attention sequence, preserving their order except at the wraparound. For H2, keep both 13-day windows 28 days apart and rotate the observed daily series across all 365 possible offsets. For each check, count the number of shifted absolute statistics at least as large as the observed absolute statistic, including the original alignment.

| Check | Observed statistic | At least as extreme / all shifts |
|---|---:|---:|
| H1: Broad vs monthly inflation | ρ = −0.245 | 5/12 (41.7%) |
| H1: Strict price vs monthly inflation | ρ = +0.224 | 6/12 (50.0%) |
| H1: Distinct broad names vs monthly inflation | ρ = −0.280 | 4/12 (33.3%) |
| H2: Broad post-minus-pre | +1.672 pp | 1/365 (0.27%) |
| H2: Distinct broad post-minus-pre | +1.324 pp | 5/365 (1.37%) |
| H2: Strict-price post-minus-pre | +0.095 pp | 90/365 (24.66%) |

**H1 is not supported:** the aligned monthly associations are not unusual compared with shifted alignments. **H2 is descriptively supported for broad vocabulary:** the observed rise (post minus pre) has the largest absolute contrast across the 365 shifted placements, and remains unusual with the distinct-name measure. The strict-price rise is far less distinctive.

These are conditional randomization-reference fractions, not unconditional p-values: treating all circular shifts as equally plausible would require a uniform relative-phase assumption. Trends, seasonality, selected windows, and the year-end seam can violate that assumption. For this observational single-year project the checks are exploratory, not proof of significance, causation, or generalization. See [alignment checks](results/alignment_checks.csv) and [implementation](analysis/robustness.py).

## What the results mean

Social media offers a useful snapshot of which specific named topics appear in the feed, but that information should not substitute for quantitative indicators of the cost of living. The personal motivation is what an Angolan student might want to know about life in Türkiye; the empirical data describe Twitter lists and national consumer prices, not what I personally saw or spent.

The broad vocabulary is incomplete, and economic topics can appear under indirect slogans or names that my rules miss. Low measured visibility therefore cannot establish that the economy was ignored. The source lists represent Twitter's trend-selection system rather than a random sample of people. City and national lists are not independent. The inflation comparison has only 12 non-independent months, and there may be other relevant events and price changes. I do not extrapolate to Angola's online conversation because I have no comparable Angolan trend dataset. The election comparison is an event-timing description, not an estimate of what would have happened without the election.

## Reproduce the project

Clone or download the repository. From the project root, run:

```bash
python -m pip install -r requirements.txt
python analysis/analyze.py
python analysis/make_figures.py
python analysis/build_site.py
python -m unittest discover -s tests -v
```

On Windows, use `py` instead of `python` if needed. The raw 24 trend archives and the CPI extract are bundled. The original inflation workbook can be downloaded from [the source documentation](data/SOURCES.md) and the CPI extract recreated with `python analysis/extract_cpi.py path/to/Inflation-data.xlsx`.

| Folder | Contains |
|---|---|
| `data/` | Original trend files, CPI extract, provenance |
| `analysis/` | Parsing, text coding, statistics, charts and website generator |
| `results/` | Calculated daily/monthly data, coding audit, charts, correlations |
| `docs/` | Self-contained interactive GitHub Pages website |
| `tests/` | Reproducibility and data integrity tests |

## Assistance and reproducibility

AI assistance was used for the code, documentation, visualization and exploratory keyword audit. The data sources and calculated outputs are provided for independent review; interpretations and limitations should be understood before submission.

## References

- Najafi, A., Mugurtay, N., Zouzou, Y., Demirci, E., Demirkiran, S., Karadeniz, H. A., & Varol, O. (2024). First public dataset to study 2023 Turkish general election. *Scientific Reports*, 14, 8794. https://doi.org/10.1038/s41598-024-58006-w
- Najafi et al. (2022). #Secim2023: First Public Dataset for Studying Turkish General Election. Harvard Dataverse, V8. https://doi.org/10.7910/DVN/QJA1ZW
- Ha, J., Kose, M. A., & Ohnsorge, F. (2023). One-Stop Source: A Global Database of Inflation. *Journal of International Money and Finance*, 137, 102896. https://www.worldbank.org/en/brief/2025/05/04/inflation-database
- OSCE/ODIHR (2023). Türkiye general elections final report. https://odihr.osce.org/odihr/elections/turkiye/553966
