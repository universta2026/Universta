"""Country-specific STUDY LEVEL pages: about / why / university rows in subject_sections with
country_id + study_level_id set (specialization_id empty). These are what
/study-abroad/<country>/<subject>/<level> (and /subjects/<subject>/<level>?from=<country>) show instead of
the generic level content; the API already prefers them (see prefer_country in app/routers/subjects.py).

Usage: python gen_level_country.py [first50|next50|all]  -> default next50 (batches 5-7), one SQL file each
       python gen_level_country.py canada     -> one country
Output: backend/sql/seed_level_content_<slug>.sql (git-ignored like the specialization files; load with psql < file).
Needs no database: it covers the 6 levels that exist for every subject (the frontend-only MBA / PGDM have no rows).
"""
import os, sys, glob, importlib, html, uuid, contextlib, io

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_country_subjects as g

NS = uuid.UUID("5d0c1b7e-3a52-4c1e-9a54-6b0f4f2f7a10")
GROUPS = {"first50": ["batch2", "batch3", "batch4"], "next50": ["batch5", "batch6", "batch7"],
          "third50": ["batch8", "batch9", "batch10", "batch11", "batch12"],
          "fourth50": ["batch13", "batch14", "batch15", "batch16", "batch17"]}  # first50 also includes gen_country_subjects.C

# level slug -> (display name, what it is, who it is for, what it leads to, country-cost caveat)
LEVELS = {
 "foundation": ("Foundation", "a preparatory year that builds subject knowledge and English skills before a bachelor's degree",
                "students who have finished secondary school but do not yet meet direct-entry requirements",
                "entry to the first year of a bachelor's degree",
                "Foundation years are usually shorter than a full degree, so check the provider's own fee."),
 "pathway": ("Pathway", "a programme run with a partner university that leads into the first or second year of a degree",
             "students who want a guided route into a degree abroad",
             "direct progression to a partner university's degree if you meet the grade requirement",
             "Pathway fees are set by the provider and the partner university, so compare them before you apply."),
 "diploma": ("Diploma", "practical, career-focused study that often counts towards the second year of a bachelor's degree",
             "students who want job-ready skills, or a step towards a degree",
             "work, or credit towards a bachelor's degree",
             "Diplomas are usually shorter than a degree, so ask the college for its exact fee and credit-transfer rules."),
 "bachelors": ("Bachelor's", "your first university degree, taken after secondary school",
               "students who have finished secondary school and want a full degree",
               "graduate jobs, professional registration where the field has it, or a Master's degree",
               "The figures below are for degree-level study."),
 "masters": ("Master's", "specialist or career-change study after a bachelor's degree",
             "graduates who want to specialise, change field or prepare for research",
             "senior or specialist roles, or a PhD",
             "The figures below are for degree-level study; Master's fees can be higher or lower than undergraduate fees, so check the course page."),
 "phd": ("PhD", "original research under a supervisor, usually after a Master's degree",
         "graduates who want a career in research, academia or R&D",
         "research and academic careers, or senior technical roles in industry",
         "Many PhD students are funded through scholarships or research stipends instead of paying full fees, so ask the department what funding it offers."),
}


def load_countries(arg=None):
    """arg: a country slug, "first50", "next50", "third50", "fourth50" (default) or "all"."""
    mods = {k: dict(g.C) if k == "first50" else {} for k in GROUPS}
    for k, bs in GROUPS.items():
        for b in bs:
            with contextlib.redirect_stdout(io.StringIO()):  # the batch modules also rewrite their subject seed; harmless
                mods[k].update(importlib.import_module(b).C)
    allc = {k: v for m in mods.values() for k, v in m.items()}
    if arg in mods:
        return mods[arg]
    if arg == "all":
        return allc
    return {arg: allc[arg]}


def build(slug, c):
    cname = c["name"]
    rows = []
    for sslug, (sname, tags, grp) in g.SUBJ.items():
        for lslug, (lname, what, who, leads, costnote) in LEVELS.items():
            lead = f"{lname} in {sname}"
            about = (
                f"<p>{html.escape(lead)} in {html.escape(cname)} is {html.escape(what)}. "
                f"It suits {html.escape(who)}, and leads to {html.escape(leads)}.</p>"
                f"<p>{html.escape(c['hl'][grp])}</p>"
                f"<p>{html.escape(c['degree'])}</p>"
                f"<p>{html.escape(c['cost'])} {html.escape(costnote)}</p>"
                f"<p>{html.escape(c['visa'])}</p>"
                "<p><em>Fees, visa rules and policies change, so confirm current figures with the provider and the "
                "official government source before you apply.</em></p>"
            )
            why = (
                "<ul>"
                f"<li>{html.escape(lead)} in {html.escape(cname)} leads to {html.escape(leads)}.</li>"
                f"<li>{html.escape(c['hl'][grp])}</li>"
                f"<li>{html.escape(c['intake'])}</li>"
                f"<li>After you graduate: {html.escape(c['visa'])}</li>"
                "</ul>"
            )
            rows.append((sslug, lslug, "about", f"About {lead} in {cname}", None, about, None, 0))
            rows.append((sslug, lslug, "why", f"Why study {lead} in {cname}", None, why, None, 0))
            for i, (n, city, url) in enumerate(g.unis_for(c, tags)):
                rows.append((sslug, lslug, "university", n, city, None, url, i))
    return rows


def write(slug, c):
    rows = build(slug, c)
    out = [f"-- Country-specific STUDY LEVEL pages for {c['name']}, generated by gen_level_country.py.",
           "-- Rows: country_id + study_level_id set, no specialization. Re-runnable (deterministic ids, upsert).",
           "BEGIN;"]
    for sslug, lslug, sec, title, sub, body, url, order in rows:
        i = uuid.uuid5(NS, f"level|{slug}|{sslug}|{lslug}|{sec}|{title}")
        out.append(
            "INSERT INTO subject_sections (id, subject_id, study_level_id, country_id, section, title, subtitle, body, url, status, display_order) "
            f"SELECT '{i}', s.id, l.id, c.id, '{sec}', {g.q(title)}, {g.q(sub) if sub else 'NULL'}, {g.q(body) if body else 'NULL'}, {g.q(url) if url else 'NULL'}, 'published', {order} "
            f"FROM subjects s JOIN subject_study_levels ssl ON ssl.subject_id = s.id JOIN study_levels l ON l.id = ssl.study_level_id AND l.slug = '{lslug}', "
            f"countries c WHERE s.slug = '{sslug}' AND c.slug = '{slug}' "
            "ON CONFLICT (id) DO UPDATE SET title = EXCLUDED.title, subtitle = EXCLUDED.subtitle, body = EXCLUDED.body, url = EXCLUDED.url, status = 'published', display_order = EXCLUDED.display_order;")
    out.append("COMMIT;")
    path = os.path.join(HERE, "..", "sql", f"seed_level_content_{slug}.sql")
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
    return len(rows)


if __name__ == "__main__":
    countries = load_countries(sys.argv[1] if len(sys.argv) > 1 else "fourth50")
    total = 0
    for slug, c in countries.items():
        total += write(slug, c)
    print(len(countries), "countries,", total, "rows")
