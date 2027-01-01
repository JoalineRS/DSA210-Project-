# Data provenance

## #Seçim2023 trends (primary dataset)

Najafi, Ali; Mugurtay, Nihat; Zouzou, Yasser; Demirci, Ege; Demirkiran, Serhat; Karadeniz, Huseyin Alper; Varol, Onur (2022). *#Secim2023: First Public Dataset for Studying Turkish General Election*, Harvard Dataverse, V8. DOI: https://doi.org/10.7910/DVN/QJA1ZW

Related paper: Najafi et al. (2024), *First public dataset to study 2023 Turkish general election*, Scientific Reports 14, 8794. https://doi.org/10.1038/s41598-024-58006-w

Archive retrieved on 1 January 2027. The public V8 dataset page lists CC0 1.0. We use only the public trends folder: 12 national and 12 Istanbul monthly JSON-lines gzip files. Each snapshot is an API collection of trend names (list order) with `as_of`, `created_at`, and optional `tweet_volume`. No tweet text, user accounts or personal identifiers are required. The study counts repeated appearances because the unit is a displayed trend slot in a snapshot, NOT an individual tweet or person.

File identifier manifest: `source_files.csv`. SHA-256, retained slots and raw snapshot counts: `../results/source_manifest.csv`.

## World Bank global inflation database (supplementary)

Ha, Jongrim, M. Ayhan Kose, and Franziska Ohnsorge (2023). “One-Stop Source: A Global Database of Inflation.” *Journal of International Money and Finance* 137, 102896. https://www.worldbank.org/en/brief/2025/05/04/inflation-database

Direct workbook: https://thedocs.worldbank.org/en/doc/1ad246272dbbc437c74323719506aa0c-0350012021/original/Inflation-data.xlsx (retrieved 1 January 2027, April 2025 edition).

`cpi.csv` contains raw monthly index values from sheets `hcpi_m` (headline CPI) and `fcpi_m` (food CPI), rows for AGO and TUR, July 2021–June 2023. The first 12 months are needed to calculate year-over-year rates in the analysis period. The original full workbook is not redistributed in this package; it can be independently downloaded and processed using `python analysis/extract_cpi.py path/to/Inflation-data.xlsx`. The food series uses national sources for Angola and OECDstat for Türkiye, as identified by the workbook. The relative index compares each country with its own June 2022 base and does not compare absolute costs or identical consumer baskets.

The analysis is based on #Seçim2023 as approved by DSA210; the World Bank source supplements it with real economic indicators.

Workbook SHA-256: `03627f4c9063c79f252bad3ae3d6b851627977be690e9db0c220b08b2e139260`.

## Election dates

OSCE/ODIHR (2023), *Türkiye, General Elections, 14 May 2023, and Presidential Election, Second Round, 28 May 2023: Final Report*: https://odihr.osce.org/odihr/elections/turkiye/553966
