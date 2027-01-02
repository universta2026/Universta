# Import guide

Nothing here has been run on the live database. The table names are a proposal: in this project the schema belongs to `backend/app/models/models.py` and Alembic, so create the tables with a migration.

## Order and keys

| Order | File | Table | Primary key | Foreign keys |
|---|---|---|---|---|
| 1 | `country_import.csv` | `countries` (exists) | `country_id` = the ID already in our `countries` table | |
| 2 | `provider_import.csv` | `scholarship_providers` | `provider_id` | |
| 3 | `scholarship_import.csv` | `scholarships` | `scholarship_id` | `provider_name` -> `scholarship_providers.provider_name` |
| 4 | `source_import.csv` | `scholarship_sources` | `source_id` | `scholarship_id` -> `scholarships` |

Do not import the country file over the live `countries` table. Use it only to match names, ISO codes and IDs.

## Values

- **Empty cell** = NULL = not known or not stated. Never turn it into 0, "No" or "Any".
- **Lists** (host_country, eligible_countries, education_level, required_documents...) are JSON arrays: `["Kenya", "Ghana"]`. PostgreSQL: `jsonb`. MySQL: `JSON`.
- **`["ALL"]`** in eligible_countries or study_destination means no limit. An empty eligible_countries means "not stated", so do not show it as open to everyone.
- **Dates** are `YYYY-MM-DD`. **Amounts** are plain numbers in the row's `currency` (ISO 4217). Percentages and amounts have their own columns.
- **Country names** are the same as `countries.name`. Four scholarships from the website list places that our table does not have (Saint Helena, Wallis and Futuna): see the DATA_QUALITY sheet.

## PostgreSQL

```sql
CREATE TABLE scholarship_providers (
  provider_id text PRIMARY KEY, provider_name text NOT NULL UNIQUE, provider_type text NOT NULL, country text,
  website_url text, official_contact_url text, description text, verification_status text
);
CREATE TABLE scholarships (
  scholarship_id text PRIMARY KEY, scholarship_name text NOT NULL, scholarship_slug text NOT NULL UNIQUE,
  provider_name text NOT NULL REFERENCES scholarship_providers (provider_name) ON UPDATE CASCADE,
  provider_type text NOT NULL, scholarship_category text NOT NULL, funding_type text,
  host_country jsonb, eligible_countries jsonb, eligible_nationalities jsonb, study_destination jsonb, eligible_universities jsonb,
  eligible_courses jsonb, eligible_fields_of_study jsonb, education_level jsonb, degree_type jsonb,
  minimum_academic_requirements text, minimum_gpa numeric(6,2), language_requirements text, age_limit smallint, gender_eligibility text,
  financial_need_requirement text, other_eligibility_conditions text, benefits_description text,
  tuition_coverage_percentage numeric(5,2) CHECK (tuition_coverage_percentage BETWEEN 0 AND 100), tuition_coverage_amount numeric(14,2),
  living_allowance text, monthly_stipend numeric(14,2), travel_allowance text, accommodation_benefits text, health_insurance text,
  other_financial_benefits text, total_funding_value numeric(14,2), currency char(3),
  application_start_date date, application_deadline date, deadline_type text,
  application_status text NOT NULL CHECK (application_status IN ('Open','Upcoming','Closed','Rolling','Not Announced','Discontinued','Unknown')),
  application_url text, official_source_url text NOT NULL, additional_source_urls jsonb, application_process text, required_documents jsonb,
  selection_criteria text, scholarship_duration text, renewable text, number_of_awards integer, academic_year text, last_verified_date date NOT NULL,
  verification_status text NOT NULL CHECK (verification_status IN ('Verified','Partially Verified','Unverified','Discontinued')),
  data_confidence text NOT NULL, information_notes text, created_at date NOT NULL, updated_at date NOT NULL,
  CHECK (application_start_date <= application_deadline)
);
CREATE TABLE scholarship_sources (
  source_id text PRIMARY KEY, scholarship_id text NOT NULL REFERENCES scholarships ON DELETE CASCADE, source_name text, source_url text NOT NULL,
  source_type text, country text, date_accessed date, source_reliability text, verification_notes text
);
CREATE INDEX ON scholarships USING gin (eligible_countries);
CREATE INDEX ON scholarships USING gin (study_destination);
```

Load into a staging table, then upsert, so a second import updates rows and never doubles them:

```sql
CREATE TEMP TABLE s (LIKE scholarships);
\copy s FROM 'scholarship_import.csv' WITH (FORMAT csv, HEADER true, NULL '')
INSERT INTO scholarships SELECT * FROM s
ON CONFLICT (scholarship_id) DO UPDATE SET
  application_status = EXCLUDED.application_status, last_verified_date = EXCLUDED.last_verified_date  -- and every other column except scholarship_id, scholarship_slug, created_at
WHERE scholarships.updated_at <= EXCLUDED.updated_at;
```

Scholarships open to a country: `WHERE eligible_countries @> '["Kenya"]' OR eligible_countries @> '["ALL"]'`.

## MySQL 8

Same tables with `jsonb` -> `JSON`, `text` keys -> `VARCHAR(191)`, `numeric` -> `DECIMAL`, no gin indexes. Load with `LOAD DATA LOCAL INFILE ... CHARACTER SET utf8mb4 FIELDS TERMINATED BY ',' ENCLOSED BY '"' IGNORE 1 LINES`, with `NULLIF(@col, '')` for each column. Upsert with `INSERT ... ON DUPLICATE KEY UPDATE`.

## Duplicates and edits

- `scholarship_id` never changes, so match on it, not on the name.
- Possible duplicates are only marked in DATA_QUALITY. A person decides.
- If editors change rows in Directus, leave those columns out of the `DO UPDATE SET` list, or the next import overwrites their work.
- Show visitors only rows that an editor has approved. `information_notes` is for editors.
