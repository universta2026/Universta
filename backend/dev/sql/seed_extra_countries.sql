-- Adds the 32 extra countries / territories that have universities but are not in seed_countries.sql
-- (195 + 32 = 227 places, the same set as the universities data). Names and ISO codes come from the
-- universities index files (backend/Universities data/<Continent>/_<Continent>_Index.xlsx).
-- Safe to run twice (skips a slug that already exists). Then links the universities of these places to their country row.
INSERT INTO countries (id, name, slug, country_code, status, display_order) VALUES
 (gen_random_uuid(), 'American Samoa', 'american-samoa', 'AS', 'published', 196),
 (gen_random_uuid(), 'Anguilla', 'anguilla', 'AI', 'published', 197),
 (gen_random_uuid(), 'Aruba', 'aruba', 'AW', 'published', 198),
 (gen_random_uuid(), 'Bermuda', 'bermuda', 'BM', 'published', 199),
 (gen_random_uuid(), 'British Virgin Islands', 'british-virgin-islands', 'VG', 'published', 200),
 (gen_random_uuid(), 'Cayman Islands', 'cayman-islands', 'KY', 'published', 201),
 (gen_random_uuid(), 'Cook Islands', 'cook-islands', 'CK', 'published', 202),
 (gen_random_uuid(), 'Curacao', 'curacao', 'CW', 'published', 203),
 (gen_random_uuid(), 'Faroe Islands', 'faroe-islands', 'FO', 'published', 204),
 (gen_random_uuid(), 'French Guiana', 'french-guiana', 'GF', 'published', 205),
 (gen_random_uuid(), 'French Polynesia', 'french-polynesia', 'PF', 'published', 206),
 (gen_random_uuid(), 'Gibraltar', 'gibraltar', 'GI', 'published', 207),
 (gen_random_uuid(), 'Greenland', 'greenland', 'GL', 'published', 208),
 (gen_random_uuid(), 'Guadeloupe', 'guadeloupe', 'GP', 'published', 209),
 (gen_random_uuid(), 'Guam', 'guam', 'GU', 'published', 210),
 (gen_random_uuid(), 'Hong Kong', 'hong-kong', 'HK', 'published', 211),
 (gen_random_uuid(), 'Isle of Man', 'isle-of-man', 'IM', 'published', 212),
 (gen_random_uuid(), 'Jersey', 'jersey', 'JE', 'published', 213),
 (gen_random_uuid(), 'Kosovo', 'kosovo', 'XK', 'published', 214),
 (gen_random_uuid(), 'Macau', 'macau', 'MO', 'published', 215),
 (gen_random_uuid(), 'Mayotte', 'mayotte', 'YT', 'published', 216),
 (gen_random_uuid(), 'Montserrat', 'montserrat', 'MS', 'published', 217),
 (gen_random_uuid(), 'New Caledonia', 'new-caledonia', 'NC', 'published', 218),
 (gen_random_uuid(), 'Niue', 'niue', 'NU', 'published', 219),
 (gen_random_uuid(), 'Northern Mariana Islands', 'northern-mariana-islands', 'MP', 'published', 220),
 (gen_random_uuid(), 'Puerto Rico', 'puerto-rico', 'PR', 'published', 221),
 (gen_random_uuid(), 'Reunion', 'reunion', 'RE', 'published', 222),
 (gen_random_uuid(), 'Sint Maarten', 'sint-maarten', 'SX', 'published', 223),
 (gen_random_uuid(), 'Taiwan', 'taiwan', 'TW', 'published', 224),
 (gen_random_uuid(), 'Turks and Caicos Islands', 'turks-and-caicos-islands', 'TC', 'published', 225),
 (gen_random_uuid(), 'US Virgin Islands', 'us-virgin-islands', 'VI', 'published', 226),
 (gen_random_uuid(), 'Western Sahara', 'western-sahara', 'EH', 'published', 227)
ON CONFLICT (slug) DO NOTHING;

-- Universities loaded before these countries existed have country_id = NULL: link them by ISO code.
UPDATE universities u
SET country_id = c.id
FROM countries c
WHERE u.country_id IS NULL AND u.country_code = c.country_code;

-- OPTIONAL: the new rows get display_order 196+, so they list after Zimbabwe. To sort all countries A-Z again, run:
-- UPDATE countries c SET display_order = r.n FROM (SELECT id, ROW_NUMBER() OVER (ORDER BY name) AS n FROM countries) r WHERE c.id = r.id;
-- (this overwrites any display_order you set by hand in Directus).
