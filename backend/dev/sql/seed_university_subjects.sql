-- Links universities to the subjects they offer (table university_subjects).
-- Source: the curated per-country university lists of the subject pages (subject_sections, section = 'university',
-- no specialization / level), matched to the `universities` table by exact name. Only published universities.
-- Safe to run more than once. Does NOT delete anything.
INSERT INTO university_subjects (id, university_id, subject_id)
SELECT gen_random_uuid(), x.uid, x.subject_id
FROM (
    SELECT DISTINCT ss.subject_id, u.id AS uid
    FROM subject_sections ss
    JOIN universities u ON u.name = ss.title AND u.status = 'published'
    WHERE ss.section = 'university'
      AND ss.specialization_id IS NULL
      AND ss.study_level_id IS NULL
      AND ss.title <> 'Updated in future'
) x
ON CONFLICT (university_id, subject_id) DO NOTHING;
