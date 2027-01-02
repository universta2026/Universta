# Global scholarship research

Collects scholarships from official pages, checks each fact against the page text, and writes the files for the backend. Data only: nothing here touches the website or the live database.

## What to use

| File | For |
|---|---|
| `output/GLOBAL_SCHOLARSHIP_DATABASE.xlsx` | The workbook: scholarships, providers, countries, batch tracker, sources, data quality, allowed values |
| `output/scholarship_import.csv`, `provider_import.csv`, `country_import.csv`, `source_import.csv` | Import (UTF-8) |
| `output/scholarship_schema.json` | JSON Schema of one scholarship |
| `IMPORT_GUIDE.md` | Tables, keys and upsert for PostgreSQL and MySQL |
| `DATA_DICTIONARY.md` | Every column |
| `output/batch_reports/` | What each batch found, and what is left per country |

## Commands

Run from this folder. First time: `python -m venv venv`, then `venv/Scripts/python -m pip install -r requirements.txt`.

```
python main.py status      where we are, and the next batch
python main.py fetch 3     read every page quoted in records/batch_003.json
python main.py ingest 3    check, save, update all files, back up
python main.py check       test the finished files
python main.py links       test every official URL
python -m crawler.peek URL [--start REGEX] [--chars N]    read one page while researching
```

## How a batch works

1. Research the 10 countries (`status` names them): government, universities, organisations, international programmes, and awards from other countries for their students. Search engines and scholarship sites are only for finding leads.
2. Write `records/batch_NNN.json`. Each record has an `evidence` list: page, exact quote, and what it proves (`eligibility`, `funding`, `dates`...). `records/batch_001.json` is the example. Leads that fail go in `rejected`, with the reason.
3. `fetch`, then `ingest`. Every batch is saved and backed up before the next one. Running a batch again is safe: IDs stay the same, and a better checked row is never replaced by a weaker one.

`records/` and `database/store.json` are the source of truth. Keep them in git. `store.json` also holds the permanent IDs.

## Verification

The program decides the status, not the researcher.

- **Verified**: every quote is in the text of an official page, the quotes cover who can apply and what is paid, and every number and date in the row appears in them.
- **Partially Verified**: read on an official page, but something is missing or doubtful. `information_notes` says what.
- **Unverified**: no official page could be read.
- **Discontinued**: the funder says it ended.

The check proves that the facts are on the page. It does not prove that the wording in our own text columns is perfect, so an editor should read a row before it is published. `application_status` is worked out on the day of the export: run `export` again before each import.

## Limits

- Batch 0 is the 29 scholarships that were on the website already, read by hand on 29 December 2026. No quotes were kept, so they are Partially Verified.
- Pages that refuse automated reading, need a login, have a broken certificate or are pictures are not bypassed. They are in the DATA_QUALITY sheet as leads to check by hand.
- A country is Completed only when all five kinds of scholarship were searched. `scholarships_found` counts awards that the country hosts or that name it. Awards open to everyone (`["ALL"]`) are not counted.
