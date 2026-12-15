-- Links every university to the subjects / specializations its own courses are matched to
-- (courses -> course_subjects / course_specializations), so the university's Subjects section and its
-- subject pages (/universities/<slug>/<subject>) open for it. Written for the Oceania course load (160 universities have
-- courses), but it works for any university that has matched courses.
-- Safe to run more than once. Does NOT delete or change anything that already exists.
INSERT INTO university_subjects (id, university_id, subject_id)
SELECT gen_random_uuid(), x.university_id, x.subject_id
FROM (
    SELECT DISTINCT c.university_id, cs.subject_id
    FROM course_subjects cs
    JOIN courses c ON c.id = cs.course_id
    WHERE c.status = 'published'
) x
ON CONFLICT (university_id, subject_id) DO NOTHING;

INSERT INTO university_specializations (id, university_id, specialization_id)
SELECT gen_random_uuid(), x.university_id, x.specialization_id
FROM (
    SELECT DISTINCT c.university_id, cs.specialization_id
    FROM course_specializations cs
    JOIN courses c ON c.id = cs.course_id
    WHERE c.status = 'published'
) x
ON CONFLICT (university_id, specialization_id) DO NOTHING;
