-- Links every university to the subjects, specializations and study levels its own courses belong to, so the
-- university pages (subjects, subject, specialization, level and the country+university versions) open for it.
-- Works for any country / continent that has courses loaded. Idempotent: adds missing links, deletes nothing.
-- Courses of every status count (link rows are not visibility; the pages filter by status themselves).
INSERT INTO university_subjects (id, university_id, subject_id)
SELECT gen_random_uuid(), x.university_id, x.subject_id
FROM (SELECT DISTINCT c.university_id, cs.subject_id FROM course_subjects cs JOIN courses c ON c.id = cs.course_id) x
ON CONFLICT (university_id, subject_id) DO NOTHING;

INSERT INTO university_specializations (id, university_id, specialization_id)
SELECT gen_random_uuid(), x.university_id, x.specialization_id
FROM (SELECT DISTINCT c.university_id, cs.specialization_id FROM course_specializations cs JOIN courses c ON c.id = cs.course_id) x
ON CONFLICT (university_id, specialization_id) DO NOTHING;

-- same mapping as the API (app/routers/courses.py: LEVEL_RULES / LEVEL_WORDING)
INSERT INTO university_study_levels (id, university_id, study_level_id)
SELECT gen_random_uuid(), x.university_id, sl.id
FROM (
    SELECT DISTINCT c.university_id,
        CASE
            WHEN c.name ~* '\m(?:MBA|Master of Business Administration)\M' THEN 'mba'
            WHEN c.name ~* '^foundation (?:program|programme|studies|year|course|certificate|diploma)|\mfoundation (?:program|programme|studies|year)\M' THEN 'foundation'
            WHEN c.name ~* '^pathway|\mpathway (?:program|programme|diploma|course)' THEN 'pathway'
            WHEN lower(c.level) = 'bachelor' THEN 'bachelors'
            WHEN lower(c.level) = 'master' THEN 'masters'
            WHEN lower(c.level) = 'doctorate' THEN 'phd'
            WHEN lower(c.level) IN ('diploma', 'certificate', 'associate degree') THEN 'diploma'
            WHEN lower(c.level) IN ('graduate certificate', 'graduate diploma') THEN 'pg'
        END AS slug
    FROM courses c
) x
JOIN study_levels sl ON sl.slug = x.slug
ON CONFLICT (university_id, study_level_id) DO NOTHING;
