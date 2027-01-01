# data/
Project-level data files that are not code. `reference/` = source datasets (QS rankings, country names, duplicate-university review).
`logs/` = DATA_LOG spreadsheets written by the loaders (load_qs_rankings.py writes DATA_LOG.xlsx here).
Per-region university/course spreadsheets stay in `backend/dev/Universities data/` because the ETL pipelines write there.
