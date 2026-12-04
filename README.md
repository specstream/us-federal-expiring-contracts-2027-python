# US Federal Contracts Over $1M Expiring in 2027: Python capture filter

A capture list in one command: 5,000 federal prime contracts over $1M that end in 2027, and `capture_filter.py`, which cuts them by NAICS code, agency, incumbent, UEI, state, set aside, business size, value and end date, then prints what is left or writes it to CSV. Standard library only, Python 3.9 or newer.

```bash
git clone https://github.com/specstream/us-federal-expiring-contracts-2027-python
cd us-federal-expiring-contracts-2027-python

# IT services work at Veterans Affairs: counts and value by NAICS, incumbent, state and end month
python capture_filter.py --naics 5415 --agency "veterans affairs" --summary

# Small business awards of $10M or more performed in Virginia, Maryland and DC, to a CSV
python capture_filter.py --state VA MD DC --min-value 10000000 --small --out dmv_small_10m.csv

# SDVOSB set asides ending before July 2027, soonest first
python capture_filter.py --set-aside sdvosb --ends-before 2027-07-01 --by-date

# Every contract a named incumbent holds, by end date
python capture_filter.py --incumbent leidos booz --by-date
```

Filters combine with AND, and a filter with several values matches any of them. `--naics` takes prefixes (`54` is the sector, `541512` one industry), `--set-aside` knows `sdvosb`, `8(a)`, `wosb` and `hubzone`, and `--data` points the script at any CSV with the same columns, such as the full list of 48,427 rows.

## The data

5,000 active US federal prime contracts with a potential value of $1M or more that reach their end date in calendar year 2027. Each row names the incumbent contractor and its UEI, the awarding agency and sub agency, the NAICS code, the potential and obligated value, the set aside, the place of performance, the start and end dates, and the USAspending.gov award page it came from.

DOI: [10.5281/zenodo.24825654](https://doi.org/10.5281/zenodo.24825654)

The sample covers 65 agencies, 3,104 incumbents, 358 NAICS codes and 55 state and territory codes, with $251.01B of potential value between them. It is drawn from the full list of [48,427 federal contracts over $1M expiring in 2027](https://specstream.ai/data/expiring-contracts/window/2027-expirations/over-1m), which holds $1,568.58B of potential value across 14,169 incumbents.

## Files

| File | Rows | Format |
|:---|:---|:---|
| `us_federal_contracts_over_1m_expiring_2027.csv` | 5,000 | UTF 8 CSV with a header row |
| `us_federal_contracts_over_1m_expiring_2027.parquet` | 5,000 | Parquet, zstd |

## Columns

| Column | Meaning |
|:---|:---|
| `award_id` | Award ID (PIID) of the prime contract |
| `expiration_date` | Current end date of the contract, all in 2027 |
| `potential_end_date` | End date if every option is exercised |
| `start_date` | Start of the period of performance |
| `incumbent_contractor` | The prime contractor holding the award |
| `incumbent_uei` | Its SAM.gov Unique Entity ID |
| `agency`, `sub_agency` | Awarding agency and sub agency |
| `naics_code`, `naics_description` | NAICS code of the work and its title |
| `potential_value_usd` | Base and all options value in US dollars, at least 1,000,000 |
| `total_obligated_usd` | Dollars obligated so far |
| `set_aside` | Set aside type as USAspending records it, empty when none is recorded |
| `business_size` | SMALL BUSINESS or OTHER THAN SMALL BUSINESS |
| `place_of_performance_city`, `place_of_performance_state` | Where the work is done |
| `scope` | The award description, cut at 140 characters |
| `usaspending_url` | The award page on USAspending.gov |
| `specstream_agency_list_url` | Every contract of that agency expiring in 2027 on SpecStream |

Read `award_id`, `incumbent_uei` and `naics_code` as text: 16 award IDs start with a zero.

## How the 5,000 were picked

Rows whose incumbent reads as one person, or whose description names a contact, were left out first (1,352 of 48,427). The rest were grouped by agency. The Department of Defense was capped at 1,600 rows and every agency kept at least 15 rows, or all it had; the other agencies took shares in proportion to their contracts. Inside each agency, rows were taken at even steps through its contracts ranked by potential value, so each agency runs from its largest award down to $1M.

Agency shares in this file are therefore not the shares of the full list. In the full list of 48,427: Department of Defense 23,080, Veterans Affairs 4,684, Health and Human Services 3,095, Homeland Security 3,047, GSA 1,633, Transportation 1,538, Justice 1,417, State 1,312, Interior 1,284, Commerce 1,135, NASA 809 and Energy 647.

In the sample, 2,812 rows are small business awards and 2,188 are not. September 2027 holds the most end dates (1,094 rows), at the close of the federal fiscal year. The commonest NAICS codes are 541519 Other Computer Related Services (565), 541330 Engineering Services (387) and 541715 Research and Development (317). Virginia (892), DC (728) and Maryland (485) lead the places of performance.

## Checks

Both files were checked by script before upload: exactly 5,000 rows, 0 email addresses, 0 phone numbers and 0 "@" characters in any cell of the CSV or the Parquet, and strict UTF 8.

## The full data on SpecStream

* [48,427 federal contracts over $1M expiring in 2027](https://specstream.ai/data/expiring-contracts/window/2027-expirations/over-1m): the newest 100 rows for $15, the full list for $564.27, or the Monthly Pro Pass at $49 a month (5,000 rows a month and API access).
* [Expiring federal contracts](https://specstream.ai/data/expiring-contracts): 302,528 active prime contracts ending by December 31, 2028, on 59,906 pages by agency, NAICS code, state, set aside, incumbent, value and window.
* [All 233,285 contracts expiring in 2027](https://specstream.ai/data/expiring-contracts/window/2027-expirations), and by agency, such as [3,115 NASA contracts expiring in 2027](https://specstream.ai/data/expiring-contracts/window/2027-expirations/national-aeronautics-and-space-administration).
* [Expiring contract lookup](https://specstream.ai/tools/expiring-contract-lookup): search incumbents, NAICS codes, agencies and award IDs in the browser.
* By API: `GET https://api.specstream.ai/v1/data/lists?page=/data/expiring-contracts/window/2027-expirations/over-1m` describes the list with its row count and price, and `GET /v1/data/lists/rows` returns the rows with an API key. New accounts get $2 of credit, no card: [sign up](https://specstream.ai/signup).
* The [Search API](https://specstream.ai/docs/search-api) answers questions about an incumbent or an agency from the live web, with a source for each value. [Search packs](https://specstream.ai/deals#packs) start at 80,000 fast searches for $49, paid once.

## Source and license

Source: USAspending.gov prime contract award records, read on December 4, 2026. The sample is published by SpecStream SAS under CC BY 4.0. Cite it as: SpecStream SAS (2026). US Federal Contracts Over $1M Expiring in 2027 (5,000 Contract Sample). Zenodo. https://doi.org/10.5281/zenodo.24825654

## Same data elsewhere

[Hugging Face](https://huggingface.co/datasets/SpecStreamAI/us-federal-expiring-contracts-2027), [Kaggle](https://www.kaggle.com/datasets/specstream/us-federal-expiring-contracts-2027) and [Zenodo](https://doi.org/10.5281/zenodo.24825654).


## License

The code is under the MIT License (see `LICENSE`). The data in `data/` is under CC BY 4.0, credit SpecStream SAS.
