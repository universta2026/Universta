-- Directus presentation settings for the universities table and its link tables.
-- Run AFTER "alembic upgrade head" (tables must exist). Only writes Directus metadata
-- (directus_collections / fields / relations); never creates or alters application tables.
-- Safe to run more than once. Afterwards: docker compose restart directus
--
-- Needs migration b2c3d4e5f6a7 (junction tables need a single id primary key for Directus).
-- Link tables university_subjects / university_specializations / university_study_levels are
-- hidden junction collections (many-to-many) so editors can attach subjects, courses and
-- levels to a university from the university screen.

BEGIN;

-- 1) Collections ---------------------------------------------------------------
INSERT INTO directus_collections (collection, icon, note, display_template, hidden, singleton, sort_field, accountability)
VALUES ('universities', 'school',
        'Higher education institutions by country and city. Link them to subjects and courses for the future university pages.',
        '{{name}} ({{city}}, {{country_name}})', false, false, NULL, 'all')
ON CONFLICT (collection) DO UPDATE SET
    icon = EXCLUDED.icon, note = EXCLUDED.note, display_template = EXCLUDED.display_template,
    hidden = EXCLUDED.hidden, singleton = EXCLUDED.singleton, sort_field = EXCLUDED.sort_field;

INSERT INTO directus_collections (collection, icon, hidden, singleton, accountability)
VALUES ('university_subjects', 'import_export', true, false, 'all'),
       ('university_specializations', 'import_export', true, false, 'all'),
       ('university_study_levels', 'import_export', true, false, 'all')
ON CONFLICT (collection) DO UPDATE SET hidden = true, icon = EXCLUDED.icon;

-- 2) Fields of universities (re-created each run) --------------------------------
DELETE FROM directus_fields WHERE collection = 'universities';

INSERT INTO directus_fields
    (collection, field, special, interface, options, display, display_options, readonly, hidden, sort, width, note, required)
VALUES
('universities', 'id', 'uuid', 'input', NULL, NULL, NULL, true, true, 1, 'full', NULL, false),
('universities', 'name', NULL, 'input', NULL, NULL, NULL, false, false, 2, 'full', 'Institution name in English.', true),
('universities', 'status', NULL, 'select-dropdown', '{"choices": [{"text": "Draft", "value": "draft"}, {"text": "Pending review", "value": "pending_review"}, {"text": "Published", "value": "published"}, {"text": "Archived", "value": "archived"}]}'::json, 'labels', NULL, false, false, 3, 'half', 'Only "Published" universities will appear on the website.', true),
('universities', 'is_popular', 'cast-boolean', 'boolean', '{"label":"Popular"}'::json, NULL, NULL, false, false, 4, 'half', 'Highlight on the website.', false),
('universities', 'country_id', 'm2o', 'select-dropdown-m2o', '{"template":"{{name}}"}'::json, 'related-values', '{"template":"{{name}}"}'::json, false, false, 5, 'full', 'Empty for territories that are not in the Countries list (e.g. Hong Kong, Puerto Rico).', false),
('universities', 'country_name', NULL, 'input', NULL, NULL, NULL, false, false, 6, 'half', 'Country name as in the source data.', false),
('universities', 'country_code', NULL, 'input', NULL, NULL, NULL, false, false, 7, 'half', 'ISO code, e.g. IN, GB.', false),
('universities', 'continent', NULL, 'input', NULL, NULL, NULL, false, false, 8, 'half', NULL, false),
('universities', 'city', NULL, 'input', NULL, NULL, NULL, false, false, 9, 'half', NULL, false),
('universities', 'region', NULL, 'input', NULL, NULL, NULL, false, false, 10, 'half', 'Region / state / province.', false),
('universities', 'other_campus_cities', NULL, 'input-multiline', NULL, NULL, NULL, false, false, 11, 'full', NULL, false),
('universities', 'institution_type', NULL, 'input', NULL, NULL, NULL, false, false, 12, 'half', 'University, Medical / Health Sciences, Business ...', false),
('universities', 'ownership', NULL, 'select-dropdown', '{"choices": [{"text": "Public", "value": "Public"}, {"text": "Private", "value": "Private"}, {"text": "Not specified", "value": "Not specified"}]}'::json, 'labels', NULL, false, false, 13, 'half', NULL, false),
('universities', 'official_category', NULL, 'input', NULL, NULL, NULL, false, false, 14, 'half', 'Official category / level (from national registers).', false),
('universities', 'founded_year', NULL, 'input', NULL, NULL, NULL, false, false, 15, 'half', 'Year founded.', false),
('universities', 'acronym', NULL, 'input', NULL, NULL, NULL, false, false, 16, 'half', NULL, false),
('universities', 'name_local', NULL, 'input', NULL, NULL, NULL, false, false, 17, 'full', 'Name in the local language.', false),
('universities', 'slug', NULL, 'input', NULL, NULL, NULL, false, false, 18, 'full', 'Used in the future university page URL. Unique.', true),
('universities', 'website', NULL, 'input', NULL, NULL, NULL, false, false, 19, 'full', 'Must start with https:// or http://', false),
('universities', 'total_students', NULL, 'input', NULL, NULL, NULL, false, false, 20, 'half', 'Total students (ISCED 5-7), where reported.', false),
('universities', 'international_students', NULL, 'input', NULL, NULL, NULL, false, false, 21, 'half', 'International students, where reported.', false),
('universities', 'international_students_status', NULL, 'input', NULL, NULL, NULL, false, false, 22, 'full', NULL, false),
('universities', 'data_confidence', NULL, 'select-dropdown', '{"choices": [{"text": "High", "value": "High"}, {"text": "Medium", "value": "Medium"}, {"text": "Low", "value": "Low"}]}'::json, 'labels', NULL, false, false, 23, 'half', 'High = in an official register or confirmed by ROR and Wikidata.', false),
('universities', 'needs_verification', 'cast-boolean', 'boolean', '{"label":"Needs verification"}'::json, NULL, NULL, false, false, 24, 'half', 'Source data was weak or the city unknown. Check before publishing.', false),
('universities', 'sources', NULL, 'input', NULL, NULL, NULL, false, false, 25, 'full', NULL, false),
('universities', 'ror_id', NULL, 'input', NULL, NULL, NULL, false, false, 26, 'half', NULL, false),
('universities', 'wikidata_id', NULL, 'input', NULL, NULL, NULL, false, false, 27, 'half', NULL, false),
('universities', 'official_register_id', NULL, 'input', NULL, NULL, NULL, false, false, 28, 'half', NULL, false),
('universities', 'display_order', NULL, 'input', NULL, NULL, NULL, false, false, 29, 'half', 'Lower numbers appear first.', false),
('universities', 'created_at', 'date-created', 'datetime', NULL, 'datetime', NULL, true, true, 30, 'half', NULL, false),
('universities', 'updated_at', 'date-updated', 'datetime', NULL, 'datetime', NULL, true, true, 31, 'half', NULL, false);

-- 3) Relations ------------------------------------------------------------------
DELETE FROM directus_relations WHERE many_collection = 'universities' AND many_field = 'country_id';
INSERT INTO directus_relations (many_collection, many_field, one_collection, one_field, one_deselect_action)
VALUES ('universities', 'country_id', 'countries', NULL, 'nullify');

-- junction fields (hidden)
DELETE FROM directus_fields WHERE collection IN ('university_subjects','university_specializations','university_study_levels');
INSERT INTO directus_fields (collection, field, special, interface, hidden, sort, width)
VALUES
('university_subjects', 'id', 'uuid', 'input', true, 0, 'full'),
('university_specializations', 'id', 'uuid', 'input', true, 0, 'full'),
('university_study_levels', 'id', 'uuid', 'input', true, 0, 'full'),
('university_subjects', 'university_id', NULL, 'select-dropdown-m2o', true, 1, 'half'),
('university_subjects', 'subject_id', NULL, 'select-dropdown-m2o', true, 2, 'half'),
('university_specializations', 'university_id', NULL, 'select-dropdown-m2o', true, 1, 'half'),
('university_specializations', 'specialization_id', NULL, 'select-dropdown-m2o', true, 2, 'half'),
('university_study_levels', 'university_id', NULL, 'select-dropdown-m2o', true, 1, 'half'),
('university_study_levels', 'study_level_id', NULL, 'select-dropdown-m2o', true, 2, 'half');

DELETE FROM directus_relations WHERE many_collection IN ('university_subjects','university_specializations','university_study_levels');
INSERT INTO directus_relations (many_collection, many_field, one_collection, one_field, junction_field, one_deselect_action)
VALUES
('university_subjects', 'university_id', 'universities', 'subjects', 'subject_id', 'delete'),
('university_subjects', 'subject_id', 'subjects', NULL, 'university_id', 'nullify'),
('university_specializations', 'university_id', 'universities', 'specializations', 'specialization_id', 'delete'),
('university_specializations', 'specialization_id', 'specializations', NULL, 'university_id', 'nullify'),
('university_study_levels', 'university_id', 'universities', 'study_levels', 'study_level_id', 'delete'),
('university_study_levels', 'study_level_id', 'study_levels', NULL, 'university_id', 'nullify');

-- 4) Alias fields on universities: the M2M pickers --------------------------------
INSERT INTO directus_fields
    (collection, field, special, interface, options, display, display_options, readonly, hidden, sort, width, note, required)
VALUES
('universities', 'subjects', 'm2m', 'list-m2m', '{"template":"{{subject_id.name}}"}'::json, 'related-values', '{"template":"{{subject_id.name}}"}'::json, false, false, 100, 'full', 'Subjects this university teaches. Will drive the subject pages.', false),
('universities', 'specializations', 'm2m', 'list-m2m', '{"template":"{{specialization_id.name}}"}'::json, 'related-values', '{"template":"{{specialization_id.name}}"}'::json, false, false, 101, 'full', 'Courses (specializations) offered. Will drive the course pages.', false),
('universities', 'study_levels', 'm2m', 'list-m2m', '{"template":"{{study_level_id.name}}"}'::json, 'related-values', '{"template":"{{study_level_id.name}}"}'::json, false, false, 102, 'full', 'Study levels offered (Bachelor, Master ...).', false);

COMMIT;
