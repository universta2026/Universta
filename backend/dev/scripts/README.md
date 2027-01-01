# backend/dev/scripts/
Run from anywhere, e.g. `python backend/dev/scripts/loaders/load_courses.py oceania` (each script adds `backend/` to sys.path itself).
- `loaders/` – scripts that write data into the database (universities, courses, QS ranks, OpenAlex subjects, India pages/exams/visa/scholarships, fee parts) plus `generate_seed_from_excel.py`.
- `tools/`   – helpers that produce files: `make_openalex_crosswalk.py` (-> `openalex_crosswalk.csv`), `make_update_log.py` (Word log).
