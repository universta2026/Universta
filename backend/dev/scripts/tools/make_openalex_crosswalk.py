"""Generate openalex_crosswalk.csv: OpenAlex subfield -> our subject slug(s).

This is a DRAFT for a human to review/edit (the CSV is the source of truth afterwards; re-running this overwrites it).
A subfield can map to several subjects (separate with ';'). Leave the subjects cell empty to ignore a subfield.
Usage (from backend/):  python make_openalex_crosswalk.py
"""
import csv
import json
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))  # backend/scripts/tools
OUT = os.path.join(HERE, "openalex_crosswalk.csv")

S = dict(
    AG="agriculture-environmental-sciences", ARC="architecture-built-environment",
    AHSS="arts-humanities-social-sciences", BUS="business-management",
    CIT="computing-information-technology", EDU="education-pgce-teaching", ENG="engineering", SCI="science",
    CRE="creative-arts-design-communication", COM="communication-media-journalism",
    HLT="health-medicine-veterinary-studies", LAW="law", HOS="hospitality-tourism-events", SPT="sports-exercise",
    PSY="psychology-behavioural-sciences", AVI="aviation-aerospace", MAR="maritime-shipping",
    MED="media-entertainment-gaming", POL="public-policy-government-international-studies",
    ECO="economics-finance", MAT="mathematics-statistics", BIO="biological-life-sciences",
    PHA="pharmaceutical-pharmaceutical-sciences", SW="social-work-community-services",
    TRN="transport-logistics", ENE="energy-oil-gas", SEC="security-defence-emergency-management",
    EMG="emerging-interdisciplinary-subjects", HCF="hospitality-culinary-food",
)

# OpenAlex field -> default subjects for every subfield in it
FIELD = {
    "Agricultural and Biological Sciences": "AG BIO", "Arts and Humanities": "AHSS",
    "Biochemistry, Genetics and Molecular Biology": "BIO", "Business, Management and Accounting": "BUS",
    "Chemical Engineering": "ENG", "Chemistry": "SCI", "Computer Science": "CIT", "Decision Sciences": "BUS",
    "Dentistry": "HLT", "Earth and Planetary Sciences": "SCI", "Economics, Econometrics and Finance": "ECO",
    "Energy": "ENE", "Engineering": "ENG", "Environmental Science": "AG", "Health Professions": "HLT",
    "Immunology and Microbiology": "BIO HLT", "Materials Science": "ENG SCI", "Mathematics": "MAT",
    "Medicine": "HLT", "Neuroscience": "BIO HLT", "Nursing": "HLT", "Pharmacology, Toxicology and Pharmaceutics": "PHA",
    "Physics and Astronomy": "SCI", "Psychology": "PSY", "Social Sciences": "AHSS", "Veterinary": "HLT",
}
# OpenAlex subfield id -> subjects (overrides the field default)
SUB = {
    "1106": "AG HCF", "1105": "BIO AG", "1104": "BIO AG", "1109": "BIO", "1103": "AG BIO",
    "1213": "AHSS CRE", "1210": "AHSS CRE",
    "1306": "BIO HLT", "1308": "BIO HLT", "1313": "BIO HLT", "1310": "BIO HLT", "1302": "BIO HLT",
    "1409": "BUS HOS", "1404": "BUS CIT",
    "1502": "ENG BIO", "1503": "ENG SCI",
    "1702": "CIT EMG", "1704": "CIT MED", "1711": "CIT ENG", "1708": "CIT ENG", "1705": "CIT ENG",
    "1803": "BUS MAT", "1802": "BUS CIT", "1804": "MAT",
    "1912": "SCI AVI", "2003": "ECO BUS",
    "2105": "ENE ENG", "2104": "ENE ENG", "2102": "ENE ENG",
    "2202": "ENG AVI", "2203": "ENG TRN", "2205": "ENG ARC", "2215": "ARC ENG", "2216": "ARC",
    "2212": "ENG MAR", "2214": "ENG MED", "2204": "ENG HLT", "2213": "ENG SEC",
    "2305": "AG ENG", "2312": "AG ENG", "2308": "AG POL", "2307": "AG HLT", "2306": "AG SCI",
    "3611": "HLT PHA", "3612": "HLT SPT",
    "2614": "MAT CIT", "2610": "MAT SCI",
    "2736": "HLT PHA", "2732": "HLT SPT", "2742": "HLT SPT", "2718": "HLT CIT",
    "2802": "BIO PSY", "2805": "PSY BIO", "2803": "HLT PSY",
    "3005": "PHA HLT", "3004": "PHA HLT", "3002": "PHA HLT",
    "3204": "PSY EDU",
    "3304": "EDU AHSS", "3312": "AHSS POL", "3320": "POL AHSS", "3308": "LAW", "3305": "AHSS ARC",
    "3315": "COM MED", "3322": "ARC POL", "3313": "TRN", "3306": "HLT", "3303": "POL AHSS",
    "3321": "POL", "3311": "SEC", "3319": "PSY SW",
}


def fetch(page):
    url = f"https://api.openalex.org/subfields?per-page=200&page={page}&select=id,display_name,field"
    req = urllib.request.Request(url, headers={"User-Agent": "universta-etl"})
    return json.load(urllib.request.urlopen(req, timeout=60))["results"]


def main():
    rows = fetch(1) + fetch(2)
    out = []
    for r in sorted(rows, key=lambda r: (r["field"]["display_name"], r["display_name"])):
        sid = r["id"].rsplit("/", 1)[1]
        codes = SUB.get(sid) or FIELD[r["field"]["display_name"]]
        out.append((sid, r["field"]["display_name"], r["display_name"], ";".join(S[c] for c in codes.split())))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["subfield_id", "field", "subfield", "subjects"])
        w.writerows(out)
    print(f"wrote {len(out)} rows to {OUT}")


if __name__ == "__main__":
    main()
