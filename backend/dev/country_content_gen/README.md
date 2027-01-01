# Country-specific subject / specialization content

Generators for `subject_sections` rows that have `country_id` set (see migration `f7b4d2e8a1c5`).

- `gen_country_subjects.py` - data + writer for batch 1 (10 countries) -> `seed_subject_content_by_country.sql`
- `batch2.py`, `batch3.py` - batches 2 and 3 (10 countries each) -> `seed_subject_content_by_country_batch{2,3}.sql`
- `gen_spec_country.py <country-slug>` - all specialization pages of one country -> `seed_specialization_content_<slug>.sql`
  (needs the docker `backend-db-1` container running; the generated files are ~4 MB each and are git-ignored,
  so regenerate them with this script and load with `psql < file`)

Fees, visa and post-study rules in the data are hedged summaries: verify against official sources before launch.
