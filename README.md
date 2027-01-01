# From Angola to Türkiye: Beyond the Digital Narrative

**Joaline Sebastiao · DSA210 · Fall 2026 · Sabancı University**

[**View the interactive project website**](https://joaliners.github.io/DSA210-Project-/)

*Can Twitter trends tell an international student how quickly the cost of living is changing?*

As an Angolan student studying in Türkiye, I wanted to understand whether online conversations during the 2023 Turkish election period reflected the economic pressures I would want to know about when moving to another country. I use Türkiye's #Seçim2023 trend data and compare real price developments in Türkiye with Angola, my home country.

**Research question:** How did economic topic visibility on the national and Istanbul trend lists relate to Turkish inflation during July 2022–June 2023, and how did consumer and food prices change in Türkiye compared with Angola?

## Main finding

**Trending topics highlighted shifts in economic attention, especially around the election, but did not reliably track the magnitude of monthly inflation.** Food prices grew particularly quickly in Türkiye relative to Angola. The post-election increase in economic attention was largely associated with currency and broad price/pay-hike vocabulary.

| Data at a glance | |
|---|---:|
| Countries in CPI comparison | 2 |
| Trend-list snapshots | 92,549 |
| Topic appearances recorded | 4,512,953 |
| Matched daily observations | 365 days in each of 2 regions |
| Monthly inflation comparisons | 12 months |

The findings and figures below can be reviewed directly on GitHub, without any downloads. The [interactive website source](docs/index.html), [technical methods](analysis/METHODS.md), [data provenance](data/SOURCES.md) and [calculated outputs](results/) are available for deeper review.

## 1. The real economy: Türkiye versus Angola

![Consumer and food price comparison in Türkiye and Angola](results/price_comparison.png)

| Price development (June 2022–June 2023) | Türkiye | Angola |
|---|---:|---:|
| Headline CPI increase | **38.2%** | **11.2%** |
| Food CPI increase | **53.9%** | **13.2%** |
| Buying power of 100 fixed local units, headline basket | 72.4 | 89.9 |
| Buying power of 100 fixed local units, food basket | 65.0 | 88.3 |

Türkiye's headline price increase was 27.0 percentage points higher than Angola's, and the food-price increase was 40.7 points higher. Food prices also rose 15.7 points more than headline prices in Türkiye, compared with 2.0 points in Angola. That distinction matters for students who need to plan food and everyday expenses.

These are **within-country changes in national price indices**, not a comparison of absolute prices, identical baskets or individual spending. The buying-power example assumes a fixed nominal budget and uses each country's own index.

## 2. Did online attention track actual inflation?

![Monthly inflation and economic trend-slot share show different patterns](results/attention_alignment.png)

**H1:** Monthly economic visibility moves with Turkish headline inflation.

Economic keywords occupied only 0.596% of national trend slots on an average observed day. I compared monthly visibility with monthly price changes using Spearman rank correlation.

| Definition of national economic attention | Correlation with monthly inflation |
|---|---:|
| Broad economic vocabulary | −0.245 |
| Strict inflation/price vocabulary | +0.224 |
| First ten returned trend slots | −0.217 |
| Distinct economic names per day | −0.280 |
| Broad vocabulary, excluding currency matches | −0.196 |

All correlations are modest. Changing the vocabulary can even reverse the sign. With only 12 monthly observations, calendar-alignment checks likewise show that the observed relationships are not unusual relative to circularly shifted series. **H1 is not supported in this dataset.** See the [full results](results/correlations.csv) and [alignment checks](results/alignment_checks.csv).

## 3. What changed around the election?

![Broad and strict topic visibility by election window](results/election_attention.png)

**H2:** Economic visibility differs before the first election round and after the second.

| Average national daily matched-topic share | May 1–13 | May 14–28 | May 29–June 10 |
|---|---:|---:|---:|
| Broad economic | 0.425% | 0.702% | 2.098% |
| Broad, distinct names per day | 0.358% | 0.457% | 1.681% |
| Broad, excluding currency matches | 0.330% | 0.099% | 0.874% |
| Strict inflation/price | 0.068% | 0.000% | 0.163% |

Broad economic visibility increased by **1.672 percentage points**, almost fivefold in relative terms. The increase remains when repeated names are counted only once per day. However, it falls to **0.543 points** when all currency-coded slots are excluded. Strict inflation-related vocabulary shows a much smaller change.

The actual broad contrast is the most extreme of 365 circular window placements; when currency matches are excluded, 43 of 365 are at least as extreme. The finding is therefore **descriptively supportive of H2, but sensitive to vocabulary choice**. It is not evidence that the election caused the increase.

After the second round, recurring economic names included “Merkez Bankası” (Central Bank), “#ZamGeldi” (a price/pay hike has arrived) and currency-related terms. See the [window-level topic examples](results/window_topics.csv).

Istanbul and Türkiye showed very similar broad shares over the year (0.604% and 0.596%). A matched-day block-bootstrap range for their mean difference spans zero. These lists may overlap, so their similarity is not evidence about individual citizens' opinions.

## How the analysis works

1. **Collect and clean:** Use 24 original monthly #Seçim2023 trend archives. Convert collection timestamps to Türkiye time; check daily coverage, invalid names, empty snapshots and duplicates.
2. **Classify:** Match explicit normalized Turkish terms for prices, employment/income, currency, housing, education and elections. Broad economic matches are counted once even when multiple categories match. Strict price matches and currency-excluded results are sensitivity measures.
3. **Normalize:** Divide matching trend slots by the number of observed slots per day; average daily shares within each month. Missing tweet-volume values (56.2%) are not treated as zero.
4. **Compare:** Calculate headline and food CPI changes for both countries from the World Bank inflation database; join the Turkish inflation series with the 12 monthly attention shares.
5. **Check:** Use rank correlations, alternative vocabularies, leave-one-month-out checks, circular calendar comparisons and matched-day block bootstrapping.

**Data sources:** [#Seçim2023 (Harvard Dataverse)](https://doi.org/10.7910/DVN/QJA1ZW), [World Bank Inflation Database](https://www.worldbank.org/en/brief/2025/05/04/inflation-database) and the [OSCE election report](https://odihr.osce.org/odihr/elections/turkiye/553966). The permitted course dataset is the core of the analysis; external CPI and calendar data supplement it. All file identifiers, extraction details, credits and hashes are documented in [data/SOURCES.md](data/SOURCES.md).

## Conclusion and limitations

If I were planning my move, Twitter trends would be useful for discovering which economic topics were becoming visible, but I would not use them as my main source for estimating changes in the cost of living.

The keyword method only measures explicit names, not the sentiment or full context of tweets. A qualitative, AI-assisted [coding audit](results/coding_review.csv) found that 13 of 40 sampled matches were ambiguous; this is not independent human validation or a representative accuracy estimate. The 12 monthly points and observational election windows also limit generalization. Angola is included in the real-price comparison, not in the Twitter analysis, because there is no comparable Angolan trend dataset in this project.

## Reproducibility

Original trend archives, the CPI extract, the analysis and calculated outputs are included. To reproduce:

```bash
python -m pip install -r requirements.txt
python analysis/analyze.py
python analysis/make_figures.py
python analysis/build_site.py
python -m unittest discover -s tests -v
```

| Location | Purpose |
|---|---|
| [analysis/](analysis/) | Python analysis, rules, methods and website generator |
| [data/](data/) | Original trend archives, CPI extract and source documentation |
| [results/](results/) | Computed data, figures, sensitivity checks and topic audit |
| [docs/](docs/) | Interactive website |
| [tests/](tests/) | Data integrity and analysis checks |

AI assistance was used in the code, documentation, visualization and exploratory language audit. For the complete methods, test assumptions, source references and limitations, see [analysis/METHODS.md](analysis/METHODS.md).
