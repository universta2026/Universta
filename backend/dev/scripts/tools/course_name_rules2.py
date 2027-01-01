"""Second-stage course-name rules (used by polish_course_names.py after the delimiter clean-up).

stage2(name, uni, facts) -> (new_name, junk_reason | None)

Handles scraped card fields glued to the title ("180 ECTS credits. Language: German.", "Bac +3 Dijon false",
"Rosenheim Campus Winter Semester German"), marketing sentences after the title, repeated words, spaced degree
tags "(B. Sc.)", CRICOS / course codes and cut-off brackets; and recognises rows that are not courses at all
(FAQ questions, PDF / document links, menu blobs, staff CVs, testimonials, admission-credential lists).
"""
import re

DASH = " – "
TAG = r"\((?:[BM]\.\s?(?:Sc|A|Eng|Ed|Mus|F\.A|Ed)\.|LL\.[BM]\.|MBA|MSc|BSc|MA|BA|MEng|BEng|MFA|BFA|M\.?Ed|MMA|EdD|PhD|M\.?Sc|B\.?Sc)\)"
ABBR = {("Bachelor", "Science"): "B.Sc.", ("Bachelor", "Arts"): "B.A.", ("Bachelor", "Engineering"): "B.Eng.", ("Bachelor", "Laws"): "LL.B.",
        ("Bachelor", "Education"): "B.Ed.", ("Bachelor", "Music"): "B.Mus.", ("Bachelor", "Fine Arts"): "B.F.A.",
        ("Master", "Science"): "M.Sc.", ("Master", "Arts"): "M.A.", ("Master", "Engineering"): "M.Eng.", ("Master", "Laws"): "LL.M.",
        ("Master", "Education"): "M.Ed.", ("Master", "Music"): "M.Mus.", ("Master", "Fine Arts"): "M.F.A.",
        ("Master", "Business Administration"): "MBA"}
LANGS = r"(?:German|English|French|Spanish|Russian|Italian)"

# ------------------------------------------------------------------ not a course
JUNK2 = [
    ("FAQ / blog question", r"\?(?:\s|$)|^(?:What|When|How|Where|Which|Why|In which|On the career|With your|After your|Is the|Is it)\b|"
                            r"^(?:Bachelor|Master|MBA)\s+(?:vs\.?|and Licence:|or Mast[eè]re|without (?:a |Bachelor)|in your pocket|[–-] yes or no)\b|^Masters in management \d{4} ranking"),
    ("document / download", r"\(PDF\b|\bPDF\)?$|\.pdf\b|\bpdf, \d|\(PDF document|programme specification|course specification|Application Guidance Notes|"
                            r"^(?:Curriculum|Module Handbook|Internship Guide|Examination Regulations|Study Regulations|Study and Examination Regulations|Admission Regulations|Fact Sheet|Flyer|Study Plan|"
                            r"Certificate of (?:Arrival|acceptance|enrol))\b|timetable \(|\bHPO\b"),
    ("menu / navigation text", r"Further (?:[Dd]egree )?[Pp]rogrammes|\bStudy Information\b|colloquium|More degree programmes|Back to all|\bBACK\b|\bback Studies\b|close back|Overview of Dual|Success Stories|"
                               r"Information for (?:prospective|placement)|Current Students|Prospective Students|Show Subitems|Switching to this|Module Catalogue|"
                               r"Study Tips|Programme Content|Module Offering|Career Prospects Contact|Testimonial|Pressing this button|^Master programs\b|"
                               r"^MBA programs\b|^MBA Programmes\b|^Dual Study Degree Programmes|\bFaculties\b.*Study Programmes|Degree Programme Offering|"
                               r"Programmes at a Glance|Info with Breakfast|InfoTalk|Student Fair|Graduation We|Guest concertmaster|\{[0-9A-F-]{20,}\}|"
                               r"click to view|^(?:Bachelor|Master)\s*/$|^\w+'s degree\.? (?:Specialist|Master's) degree|^Program Program|^STUDY |"
                               r"^Bachelor's degree Specialist degree|Picture Gallery|^Academic Advisor|^Study Content|^Content of the|^From \d{4}:|"
                               r"^Master topic|Administration Office|^MBA core contents|^Master (?:key|the) |^Master Thesis Preparation|^Master of Science\)$|"
                               r"^Bachelor Bachelor Degree|^Master Master's|\bCCA: Selection"),
    ("testimonial / person", r"^[\"“]|\bRead more\b|\b(?:is responsible for|conducts church|founded \d|trains language)\b|, student of "),
    ("staff CV line", r"\b(?:19|20)\d\d\s*[-–—]\s*(?:present|ongoing)\b|\((?:19|20)\d\d\s*[–-]\s*Present\)|,\s*(?:19|20)\d\d\s*[—–-]?\s*$|Cum Laude|"
                      r"extraordinary award|\blecturer\b|^Doctorate in (?:19|20)\d\d|"
                      r"[.,]\s*(?:University of|Universidad|Universitat|Universitá|Universidade|UB\b|UNED\b|UNIR\b|UPC\b|INEFC|UPV/EHU|Faculty of Information Sciences)|"
                      r"\((?:Universidad|University|Universitat|INEFC)[^)]*$"),
    ("admission credential list", r"up to and including|when awarded|from \d{4} onwards|^Dipl[ôo]me d|Licence d'[ÉE]tudes|in any specialisation|"
                                  r"awarded post|\(pre$|\(post (?:19|20)\d\d\)|^Bachelor degree in a professional subject|^Bachelor's degree \(B\. ?Mus\.\) with"),
]
JUNK2 = [(label, re.compile(rx, re.I if label not in ("menu / navigation text", "testimonial / person") else 0)) for label, rx in JUNK2]
CV_UNIS = re.compile(r"Isabel I|EUNCET|UTAMED|Atlántico Mediterráneo")
# sources whose scraped "courses" include staff / alumni degree lists (degrees from other universities)
STAFF_CV_UNIS = re.compile(r"Isabel I|EUNCET|New Zealand College of Business|ESCUNI|International Business University|Brisbane School of Theology|"
                           r"Dijon-Burgundy|University of Cambridge|College of Micronesia|International University of Catalonia|Cardenal Herrera|"
                           r"Northland Polytechnic|Innovative University of Enga|Academy of Economic Security|College of Intensive Care|"
                           r"Royal Australian and New Zealand College")


def tag_count(s: str) -> int:
    return len(re.findall(TAG, s)) + len(re.findall(r"(?<![(\w])[BM]\.(?:Sc|A|Eng)\.(?=\s)", s))


def junk2(s: str, raw: str, uni: str) -> str | None:
    for label, rx in JUNK2:
        if label == "staff CV line" and not CV_UNIS.search(uni) and not re.search(r"present|ongoing|Present|Cum Laude", raw):
            continue
        if rx.search(s) or rx.search(raw):
            return label
    if len(re.findall(r"(?<![(\w.])[BM]\.(?:Sc|A|Eng|Ed)\.(?=\s)", raw)) >= 2:
        return "menu / navigation text"
    if re.search(r"dissertation defences|^Downloads\b|^Accreditation certificate|\[ ?pdf|^Certificate of enrollment|\(\d{4} onwards\)|enrolled before|"
                 r"from an accepted university|from the University of Luxembourg|\(\d{4} [–-] \d{4}\), the degree at|\(at\).*\(dot\)", raw, re.I):
        return "document / credential text"
    # a degree earned at ANOTHER named university (staff CVs): 'Master's Degree in Teacher Training. Antonio de Nebrija University'
    other = re.search(r"(?:\.\s+|\bat\s+|\bof\s+|\(|,\s+|\bthe\s+)((?:[A-Z][\w'’.-]*\s+){0,4}(?:University|Universidad|Universitat|Universidade)\b(?:\s+of(?:\s+[A-Z][\w'’-]*)+)?)", s)
    if other and STAFF_CV_UNIS.search(uni) and not re.search(r"(?i)pathway|awarded by|in cooperation|partner|joint|own degree", s):
        own = set(re.findall(r"[A-Za-zÀ-ÿ]{4,}", uni.lower())) - {"university", "universidad", "universitat", "college", "school", "sciences", "applied"}
        if not own & set(re.findall(r"[A-Za-zÀ-ÿ]{4,}", other.group(1).lower())):
            return "staff CV / other university"
    if re.match(r"^[^.]+\.\s+(?:[A-Z][\w'’-]+\s+){0,4}(?:University|Universidad)(?:\s+of(?:\s+[A-Z][\w-]+)+)?$", s) or re.search(r"\bof Gannon University$", s):
        return "staff CV / other university"
    if re.search(r"\bMBA\. Euncet|\bIPADE\b|Evelyn Teng|^\d{4} to \d{4}:|\bResearch on predictive|\b[A-Z][a-z]+ [A-Z][a-z]+ Student [A-Z]|“ [A-Z]", s):
        return "staff CV / testimonial"
    if re.search(r"Show sub-items|Study Plan from|^Master Study Trip|Opening Session|^Master Projects Projects|^Bachelor 1 Humanities|E-seminar|"
                 r"Internships take place|Start of Studies Study Pl|more trimesters|(?:Exit|Graduate) after Trimester|with full credit into|^MBA Class I+-(?:Term|TERM)|"
                 r"\d(?:st|nd|rd|th) YEAR - |^Frequently Asked Questions|^Academic Advising|OPEN DAYS|Open Days|^MASTER THESIS|^Master Thesis -|SUMMER CAMPUS|Summer Campus$|"
                 r"SPECIALISATION (?:ADMISSIONS|CAREERS|CURRICULUM|Boost)|Specialisation (?:Admissions|Careers|Curriculum|Boost)|expected \d\d\.\d\d\.\d{4}|\(preferably|^Master Technology at CAS|^Industrial Engineering and Management Electrical and Information Engineering Bachelor|"
                 r"^(?:Bachelor|Master) Biomechatronics", s):
        return "menu / page text"
    # page labels and sentences: 'Degree: Master of Science', 'Bachelor: fees and funding options', 'Your Future Prospects with ...'
    if re.match(r"^(?:Degree(?: awarded)?|Qualification|Academic (?:qualification|degree)|Accreditation|Elective|Specialization|Price|Abroad|"
                r"Final project|Master thesis|Master Thesis|Bachelor Thesis|Graduate (?:certificate|diploma)|University master|Bachelor|Master|"
                r"Master class|Winter intakes|Staggered starts|Double degree):\s", s):
        return "sentence / page text"
    if re.search(r"Your (?:Career|Future|Contact|Specialisation Options|journey|Programme Director|Final Project|Risk-Free)|\b[Yy]ou will\b|You earn|"
                 r"We are taking|Our (?:students|programmes|alumni)|This is what|is a pathway|must have been|must be (?:submitted|awarded|minimum)|"
                 r"are often|is a teacher training|Get to Know|Connect with Our|for Your Teams|Courses of Your Choice|that will help you|^Start Your|"
                 r"^Try the|courses are qualifying|if you are a|Admission criteria|^Master Your Skills|This is the academic title|is part of the|"
                 r"^Upon completing|Language and Learning in Your|Your Managerial Profile|a brief comparison|Thesis grade|^MBA/Master's Degrees$|"
                 r"^(?:Bachelor|Master|Specialist|Doctoral)(?:'s)? [Dd]egrees?$|understanding the differences|^Bachelor and Licence$|^Bachelor by Distance Learning$", s):
        return "sentence / page text"
    if re.search(r"\b(?:can only be|you complete|for example|available in short course|student satisfaction|subjects focused on)\b|^After (?:the|your) ", s):
        return "sentence / page text"
    if tag_count(s) >= 3 or tag_count(raw) >= 3 or re.match(r"^(?:Master|Bachelor) Programmes\b", s):
        return "menu / navigation text"
    if re.search(r"(?i)^(?:Bachelor|Master|MBA) (?:Psychology Health Economy|Management and Strategy Leadership|Master Biomedical|Bachelor Biomechatronics|"
                 r"Master Global Business Development Logistics|MBA International Management Full-Time)", s):
        return "menu / navigation text"
    if tag_count(raw) >= 2 and re.match(r"^(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?(?:, | & | and )){1,3}[A-Z][a-z]+ [A-Z]", raw):   # faculty menu: 'Law & Security Business Law (LL.B.) Tax Law (LL.B.)'
        return "menu / navigation text"
    if re.fullmatch(r"(?i)(?:Bachelors?|Masters?|Doctorate|Diploma|Degree)", s) or re.match(r"^(?:Programme Flyer|Master Degrees\b)", s):
        return "menu / navigation text"
    if len(re.findall(r"[A-Za-z]", s)) < 3:
        return "not a title"
    return None


def balance(s: str) -> str:
    """Drop ')' that close nothing, close '(' left open."""
    out, depth = [], 0
    for ch in s:
        if ch == ")":
            if depth == 0:
                continue
            depth -= 1
        elif ch == "(":
            depth += 1
        out.append(ch)
    s = "".join(out)
    if depth:
        s = s.replace("((", "(")
        s += ")" * max(0, s.count("(") - s.count(")"))
    s = re.sub(r"([a-z]{4,})\((?=[A-Za-z]{3,}[^)]*\))", r"\1 (", s)                          # 'Mathematics(Honours)', not 'BSc(Hons)'
    s = re.sub(r"\(\s*\)", "", s)
    return re.sub(r"\s{2,}", " ", s).strip(" –-")


# ------------------------------------------------------------------ rename rules
def abbr(level: str, field: str) -> str:
    return ABBR.get((level, field), f"{level} of {field}")


def stage2(s: str, uni: str, facts) -> tuple[str, str | None]:
    raw = s
    # degree tags without odd spaces: '(B. Sc.)' -> '(B.Sc.)', '(M. F. A.)' -> '(M.F.A.)'
    s = re.sub(r"\b([BM])\.\s+(Sc|A|Eng|Ed|Mus)\.", r"\1.\2.", s)
    s = re.sub(r"\b([BM])\.\s?F\.\s?A\.", r"\1.F.A.", s)
    s = re.sub(r"\(BS c\)", "(BSc)", s)

    # URLs, video links, 'opens in a new window', button text
    s = re.sub(r"\s*\(?https?://\S+\)?", "", s)
    s = re.sub(r"\s*[-–]\s*(?:ESNECA|Esneca Business School)\b", "", s)
    s = re.sub(r"\s*\(opens (?:in a )?new window\)|\s*:\s*Details & Application$|\s+(?:View course|Explore the course|Discover more \(.*\))$", "", s)
    s = re.sub(r"\s+(?:>|more|More|See more)$|(?<=\))\s+1$", "", s)
    s = re.sub(r"\s[âÂ]\s", DASH, s)                                                         # mojibake dash
    s = re.sub(r"^Career Prospects,\s+", "", s)
    m = re.match(r"^(\d+ years?) (?=[A-Z])", s)                                               # '2 years Strategic Marketing ... (MBA)'
    if m:
        facts.put("duration", m.group(1)); s = s[m.end():]
    m = re.match(r"^\w+ in the Distance Learning Programme\s+", s)
    if m:
        facts.put("mode", "Distance learning"); s = s[m.end():]
    s = re.sub(r"\s+One-year .*$", "", s)
    m = re.match(r"^\w+ in Distance Learning\s+(?=.*\()", s)
    if m:
        facts.put("mode", "Distance learning"); s = s[m.end():]
    s = re.sub(r"\s*-\s*discontinued\s*\?$", "", s)

    # leading symbols / numbering / page words
    s = re.sub(r"^(?:[↓>»•\-–]+\s*|\d+\.\s+|Main Campus\s+|Degree Programme\s+)", "", s)
    if re.match(r"^Dual Study\s+.+\(", s):
        facts.put("mode", "Dual"); s = s[len("Dual Study "):]

    # Russian cards: "Master's degree Museum Studies Language: Russian 51.04.04 Museology ..."
    m = re.match(rf"^(Master's|Bachelor's) degree (.+?) Language: ({LANGS}) \d\d\.\d\d\.\d\d (.+?)(?: Sit\w*.*)?$", s)
    if m:
        facts.put("language", m.group(3))
        s = f"{m.group(1)} Degree in {m.group(4)}{DASH}{m.group(2)}"

    # repeated leading phrase: 'Bachelor Bachelor X', 'Master of Aviation Master of Aviation', 'BISS BISS BISS-...'
    for _ in range(3):
        s2 = re.sub(r"^(.{3,70}?)\s+\1(?=\s|$|-)", r"\1", s)
        if s2 == s:
            break
        s = s2
    s = re.sub(r"^(?:DOUBLE DEGREE IN|MASTER IN|MASTER OF|UNIVERSITY MASTER'S DEGREE IN|BACHELOR'S DEGREE IN|DEGREE IN|BACHELOR IN)\s+(?=[A-Z][a-z]|MBA\b)", "", s)
    s = re.sub(r"\s+New$", "", s)
    s = re.sub(r"(?i)^(?:Master in\s+(?=MBA\b)|Master of\s+(?=Lifelong Learning Master's)|University Master's Degree in\s+(?=University Master's))", "", s)
    s = re.sub(r"\s+(?:You are here|Get in Touch|GET IN TOUCH)$", "", s)
    s = re.sub(r"\s+Category \d+ \(.*$", "", s)
    # marketing wrappers around a real programme name
    m = re.match(r"^Your (?:Virtual )?Dual (?:myStudium|Study Programme in)\s+", s)
    if m:
        facts.put("mode", "Dual"); s = s[m.end():]
    m = re.match(r"^Bachelor dual:\s+", s)
    if m:
        facts.put("mode", "Dual"); s = s[m.end():]
    s = re.sub(r"^(?:Your Study Content in|Our Master's offering at [^:]+:|New:)\s+", "", s)
    s = re.sub(r"^Your (?=[A-Z][\w&-]*(?: [A-Z&][\w&-]*)* \([^()]+\)$)", "", s)               # 'Your Physician Assistance (M.Sc.)'
    s = re.sub(r"\s+as a Starting Point for Your Career.*$|\s*\(Customise Your Program\)", "", s)
    s = re.sub(r"^(?:Your IU studies in|.+?: Your Distance Learning Degree in)\s+", "", s)
    s = re.sub(r"^(?:Limited places|NEW|New Master's programme:|New Bachelor's programme:)\s+(?=[A-Z])", "", s)
    s = re.sub(r"\s+-\s+100% online$", " online", s)
    s = re.sub(r"\s+(?:full course information|course information|- Plan [A-Z0-9]+)$", "", s)
    m = re.search(r"\s*\((\d+(?:-\d+)? semesters?)(?:\s*-\s*(?:SS|WS|WS/SS))?\)$", s)       # '(3 semesters - SS)'
    if m:
        facts.put("duration", m.group(1)); s = s[: m.start()]
    m = re.search(r"\s+(\d+) credit points$", s)
    if m:
        facts.put("credits", f"{m.group(1)} credit points"); s = s[: m.start()]
    s = re.sub(r":\s+[a-z][^:]*\byour\b.*$", "", s)                                          # ': legal and business training to broaden your ...'
    m = re.search(r"\s+online$", s)
    if m:
        facts.put("mode", "Online"); s = s[: m.start()] + " (Online)"
    m = re.match(r"^(.+?)\s+[-–]\s+(Bachelor|Master) of (Science|Arts|Engineering|Laws|Education)$", s)
    if m:
        s = f"{m.group(1)} ({abbr(m.group(2), m.group(3))})"
    s = re.sub(r"^Psychology (?=Business Psychology|Personnel and Communication Psychology)", "", s)   # FHM faculty prefix
    # TU Dortmund: 'Data Science Degree: Master of Science Start of studies: Winter semester, Summer semester'
    m = re.match(r"^(.+?) Degree: (Bachelor|Master) of (Science|Arts|Engineering|Education)\b.*?Start(?: of studies)?:\s*(.+)$", s)
    if m:
        facts.put("start", m.group(4))
        s = f"{m.group(1)} ({abbr(m.group(2), m.group(3))})"
    s = re.sub(r"(?i)\s+You Are Here$", "", s)
    s = re.sub(r",\s+a university-specific own degree \(título propio\) awarded by .*$", "", s)
    s = re.sub(r"\s*\(NEW \d\d/\d\d\)", "", s)
    s = re.sub(r"^(University Master's Degree in (.+?)) / Master in \2$", r"\1", s)
    s = re.sub(r"\s*[–:-]?\s+Your (?:Career|career|Most Versatile|Start into)\b.*$", "", s)
    m = re.search(r"\s*\((January|February|September|October|April) start\)", s)
    if m:
        facts.put("start", m.group(1)); s = s[: m.start()] + s[m.end():]
    s = re.sub(r"\s+[A-Z][A-Z ]{6,}\s*-\s*BAC \+\d.*$", "", s)
    s = re.sub(r"\s+Bac \+\d.*$", "", s)                                                     # Dijon: 'Bac +3 Dijon/Lyon false ...'
    s = re.sub(r"^Master of Science (MSc )", r"\1", s)
    s = re.sub(r"^Bachelor (B\.A\. )", r"\1", s)

    # 'X (B.A.) 180 ECTS credits. Language: German.'
    m = re.match(r"^(.+?)\*?\s+(\d+)\s*ECTS (?:credits|points)\.?\s*(?:Language:\s*(.+?)\.?)?$", s)
    if m:
        facts.put("credits", f"{m.group(2)} ECTS"); facts.put("language", m.group(3))
        s = m.group(1).rstrip("*")
    # SRH distance learning cards
    m = re.match(r"^[\w &]+? (?:in|by) Distance Learning\s+(.+?)\s+(?:Flex\s+)?(?:Bachelor|Master) of [\w ]+?\s+SRH Fernhochschule.*$", s)
    if m:
        facts.put("mode", "Distance learning"); s = m.group(1)
    # Rosenheim / Burghausen: 'Bachelor of Science X Rosenheim Campus Winter Semester German X'
    m = re.match(rf"^(Bachelor|Master) of (Science|Arts|Engineering|Laws) (.+?) .*?(Winter|Summer)(?: & (?:Winter|Summer))? Semester ({LANGS}(?: & {LANGS})?) \3$", s)
    if m:
        facts.put("language", m.group(5).replace(" & ", " and ")); facts.put("start", f"{m.group(4)} semester")
        s = f"{m.group(3)} ({abbr(m.group(1), m.group(2))})"
    # Freiberg: 'Image Crispin-I. Mokry Master of Science Geothermal Energy 3 Semesters German'
    m = re.match(rf"^Image (?:.+? )?(Bachelor|Master) of (Science|Arts|Engineering|Business Administration) (.+?) (\d+) Semesters ({LANGS}(?: {LANGS})?)$", s)
    if m:
        facts.put("duration", f"{m.group(4)} semesters"); facts.put("language", m.group(5).replace(" ", " and "))
        s = f"{m.group(3)} ({abbr(m.group(1), m.group(2))})"
    m = re.match(r"^[A-Z' ]+ - BAC \+\d [A-Z ]+? ([A-Z][a-z].+)$", s)              # 'BACHELOR IN BUSINESS - BAC +3 A ANNECY Bachelor in Business in Annecy'
    if m:
        s = m.group(1)
    # Goethe Business School nav tail
    s = re.sub(r"\s+Start Curriculum Student Profile.*$", "", s)
    # Martin Luther / Bonn: 'X (Bachelor) Bachelor of Arts (120 credits), no admission restriction (no NC)'
    m = re.match(r"^(.+?) \((?:Bachelor|Master)\) (Bachelor|Master) of ([A-Z]\w+(?: [A-Z]\w+)?) \(([\d/]+) (?:LP|CP|credits)\s*\)(?:,.*)?$", s)
    if m:
        facts.put("credits", f"{m.group(4)} ECTS")
        s = f"{m.group(1)} ({abbr(m.group(2), m.group(3))})"
    m = re.match(r"^(.+?) – (Bachelor|Master) of (Science|Arts)$", s)                       # first pass wrote 'X – Master of Science'
    if m:
        s = f"{m.group(1)} ({abbr(m.group(2), m.group(3))})"
    # Spanish multi-campus tails: '... Madrid, Valencia Blended, On-campus Spanish'
    m = re.search(r"\s+(?:(?:Madrid|Valencia|Alicante|Canary Islands|Málaga|Barcelona)(?:,\s*)?)+\s+((?:Blended|Campus-based|On-campus|Online)(?:,\s*(?:Blended|Campus-based|On-campus|Online))*)"
                  r"\s+((?:Spanish|English)(?:,\s*(?:Spanish|English))*)(?:\s+In collaboration with)?$", s)
    if m:
        facts.put("mode", m.group(1)); facts.put("language", m.group(2)); s = s[: m.start()]
    s = re.sub(r"\s+(?:On|Onlin|Online)$", "", s) if len(s) > 110 else s                   # cut-off 'Online'
    # school / faculty tails (UPC): '... Terrassa School of Industrial ... (ESEIAAT) Pre-enrolment open'
    s = re.sub(r"\s+(?:(?:Terrassa|Barcelona(?: East)?|Manresa|Castelldefels|Vilanova i la Geltrú|Igualada)\s+)?(?:Inter-University Institute|School of|Faculty of|Polytechnic School|Higher Technical School|Institute of)\b[^()]*\([A-Z]{2,}\)(?:\s+Pre-enrolment open)?$", "", s)
    s = re.sub(r"\s*\(Faculty of [^)]+\)$", "", s)
    # Blanquerna: '... Master degrees and graduate studies In-person'
    m = re.search(r"\s+(?:Master degrees and graduate studies|Own degrees|Bachelor's degrees)\s+(In-person|Online|Blended)$", s)
    if m:
        facts.put("mode", m.group(1)); s = s[: m.start()]
    # CRICOS / course codes / cut-off brackets
    s = re.sub(r"\s+[–-]\s+\d+ years? full-time,?\s*CRICOS.*$", "", s)
    s = re.sub(r"\s+CRICOS(?: Course Code)?\s*#?\w+.*$", "", s)
    s = re.sub(r"\s*\(CRICOS[^)]*\)", "", s)
    s = re.sub(r"\s+Course Code [A-Z]{3}\d{5}", "", s)
    s = re.sub(r"\s*\((?:[A-Z]{2,}\d*|RD\.? ?\d+/?|Plan|Semester \d|ErasmusMundus|EdD|Examination Regulations?|Universidad[^()]*)$", lambda x: " (EdD)" if "EdD" in x.group(0) else "", s)
    s = re.sub(r"\s*\([^()]{0,30}$", "", s)                                                   # any other cut-off bracket
    if s.count(")") > s.count("("):
        s = re.sub(r"\)\)$", ")", s)
    s = re.sub(r"\s+\d\d/\d\d/$", "", s)
    # 'Bachelor HR - 3 years'
    m = re.search(r"\s+-\s+(\d+ years?)$", s)
    if m:
        facts.put("duration", m.group(1)); s = s[: m.start()]
    # 'Bachelor of Music As of 2026/27: Jazz'
    s = re.sub(r"\s+As of (?:19|20)\d\d/\d\d:\s+", DASH, s)
    # UK: 'Quantitative Finance (MSc) Postgraduate taught This course will ...'
    s = re.sub(r"\s+(?:Postgraduate|Undergraduate) taught\b.*$", "", s)
    # 'Master Online M.Sc. Quantum Computing Duration Online, 2 years, 8 Quarters, 120 ECTS Language English View Program'
    m = re.match(r"^(?:Master|MBA) Online ((?:M\.Sc\.|MBA) .+?) Duration Online, ([^,]+), [^,]+, (\d+) ECTS Language (\w+) View Program$", s)
    if m:
        facts.put("mode", "Online"); facts.put("duration", m.group(2)); facts.put("credits", f"{m.group(3)} ECTS"); facts.put("language", m.group(4))
        s = m.group(1)
    s = re.sub(r"\s+on Teach[- ]out mode.*$", "", s)
    s = re.sub(r"\s+Previously called:.*$", "", s)
    m = re.search(r"\s+((?:\d+ (?:months|years?)) full-time|Full-time not available)\b.*Available to .*$", s)
    if m:
        facts.put("duration", m.group(1)); s = s[: m.start()]
    s = re.sub(r"\.\s+IESE \w+\.$", "", s)
    s = re.sub(r"\.\s+(?:Own degree of the UIB|UIB'?s? own degree|UIB own degree).*$", "", s)
    s = re.sub(r"\.\s+Joint degree awarded by .*$", "", s)
    s = re.sub(r"\s+-\s+(?:(?:19|20)\d\d Curriculum|Study Plan (?:19|20)\d\d(?: \(Virtual\))?|Plan (?:19|20)\d\d)", "", s)
    s = re.sub(r"\s*\(\d{4}\)", "", s)
    s = re.sub(r"\.\s+Career opportunities$|:\s+Program$", "", s)
    s = re.sub(r",?\s+recognized among the best .*$", "", s)
    s = re.sub(r"\s+\d+ (?:trimesters|years?),.*$|\s+\d+ year, .*$", "", s)                  # 'MASTER OF DESIGN 1 year, Sydney. ...'
    s = re.sub(r"^(Bachelor|Master) European (.+?) (?:Management|Real Estate|Marketing / Communication|Commerce / Sales|Finance)$",
               lambda x: f"{x.group(1)} European {x.group(2)}", s) if re.match(r"^(Bachelor|Master) European .+ (\w+)$", s) and s.split()[-1] in s.split()[:-1] else s
    m = re.match(r"^((?:Bachelor|Master) of (?:Arts|Science)) (.+?) \2\b.*$", s)            # US style 'Bachelor of Arts History History for Education'
    if m:
        s = f"{m.group(1)} in {m.group(2)}"
    s = re.sub(r"^Master Master Grande", "Master Grande", s)
    s = re.sub(r"^(.{3,60}?) - \1\b", r"\1", s)
    s = re.sub(r"\s+News$", "", s)
    s = re.sub(r"^(.{10,60}?)\s+\1\b.*\b\1$", r"\1", s)
    s = re.sub(r"^MBA MBA – ", "", s)
    s = re.sub(r"\s*>\s*(?:Study plan.*)?$", "", s)
    s = re.sub(r"\s+[A-Z]\w+ [A-Z]?\w+ and prepare to .*$", "", s)
    s = re.sub(r"^Bande à Part ", "", s)
    if uni == "Bande à Part" and s.startswith("Bachelor's Degree in Cinematography "):
        s = "Bachelor's Degree in Cinematography"
    if re.match(r"^Bachelor of Contemporary International Studies .*Major", s):
        s = "Bachelor of Contemporary International Studies"
    # Burghausen-style without trailing repeat: 'Bachelor of Science X Rosenheim Campus Winter Semester German'
    m = re.match(rf"^(Bachelor|Master) of (Science|Arts|Engineering) (.+?) (?:\S+ )*?Campus\b.*?(?:Winter|Summer)[\w &]* Semester ({LANGS}(?: & {LANGS})?)\b.*$", s)
    if m:
        facts.put("language", m.group(4).replace(" & ", " and "))
        s = f"{m.group(3)} ({abbr(m.group(1), m.group(2))})"

    # British Higher School: "Bachelor's 4 years Illustration Illustration Start of studies: Autumn"
    m = re.match(r"^(Bachelor's|Master's) (\d+ years?) (.+?) Start of studies: (\w+)$", s)
    if m:
        facts.put("duration", m.group(2)); facts.put("start", m.group(4))
        words, title = m.group(3).split(), m.group(3)
        for i in range(1, len(words)):
            if words[i] == words[0]:
                title = " ".join(words[:i])
                break
        s = f"{m.group(1)} Degree in {title}"
    s = re.sub(r"\s+As of (?:19|20)\d\d/\d\d:?\s+", DASH, s)
    s = re.sub(r"^\([^()]+\)\s+(?=[A-Z])", "", s)                                             # leading '(MBA in ...) University Master's ...'
    s = re.sub(r"\b(\w{3,}) \1$", r"\1", s)                                                   # '... in Paris Paris'
    s = re.sub(r"\s*⤓?\s*Download Brochure$", "", s)
    s = re.sub(r"(?:\s+(?:true|false|NEW))+$", "", s)                                         # card flags 'true true', 'NEW NEW'
    s = re.sub(r"\(([BM])\.\s?(Sc|A|Eng)\)", r"(\1.\2.)", s)                                 # '(M. Sc)' -> '(M.Sc.)'
    s = s.replace("Master of Sience", "Master of Science")
    s = re.sub(r"\s+Education and Humanities Qualifying$", "", s)
    m = re.search(r"\s+Online Online (\d+ Weeks)$", s)
    if m:
        facts.put("mode", "Online"); facts.put("duration", m.group(1)); s = s[: m.start()]
    s = re.sub(r"^(Bachelor European .+?)\s+(?:Marketing / Communication|Commerce / Sales)$", r"\1", s)
    m = re.search(r"\s+([BM]\.[A-Z][a-z]?\.) I (Full-time|Full-Time|Part-time)$", s)        # 'Bachelor Digital Media B.A. I Full-time'
    if m:
        facts.put("mode", "Full-time" if "ull" in m.group(2) else "Part-time"); s = f"{s[: m.start()]} ({m.group(1)})"
    m = re.search(r"\.{3}\s*Delivery Mode:\s*(\w+).*$", s)
    if m:
        facts.put("mode", m.group(1)); s = s[: m.start()]
    s = re.sub(r"\s+Fuel your .*$", "", s)
    m = re.search(r",?\s+Part-time while working$", s)
    if m:
        facts.put("mode", "Part-time while working"); s = s[: m.start()]
    s = re.sub(r"^New degree programme from (?:winter|summer) semester \d{4}/\d{4}:\s+", "", s)
    s = re.sub(r"\s+\d{4}/\d{4} Programme$|\s+(?:19|20)\d\d$", "", s)
    s = re.sub(r"\s+–\s+Programme being phased out from the .*$", "", s)
    s = re.sub(r"\.\s+UI1\.\s+Academic Year$", "", s)
    s = re.sub(r"^Double master's degree\.\s+", "", s)
    s = re.sub(r"^Master Degree Programme (M\.Sc\. .+?):\s+May to$", r"\1", s)
    s = re.sub(r"\s+Master craftsman qualification.*$", "", s)
    s = re.sub(r"\s+with specialisations .*$", "", s) if len(s) > 120 else s
    s = re.sub(r"^([^.]{10,}[a-z])\.\s+(?=[A-Z][^.]*\((?:[BM]\.|M\.A\.)|Taught in |Blended \()", lambda x: x.group(1) + DASH, s)   # 'Arts in the Social Sphere. Fine Art (B.F.A.)'
    m = re.search(r"\s+–\s+\((\d+ years? full-time)\)$", s)
    if m:
        facts.put("duration", m.group(1)); s = s[: m.start()]
    # description glued after a degree tag: 'Computer Science (B.Sc.) General Computer Science Cyber Security ...'
    m = re.match(rf"^(.{{6,}}?{TAG})\s*:?\s+(.+)$", s)
    if m and (re.match(r"[A-Z]", m.group(2)) and len(m.group(2).split()) >= 2 or len(s) > 100):
        if not re.match(r"^(?:and|or|\+|/)\b", m.group(2)):
            s = m.group(1)
    # marketing sentence after a plain title: 'Bachelor International Business The Bachelor International Business lays ...'
    # 'The/This ...' starts a sentence; a verb trigger only counts when a plain lower-case word follows ('Develop expertise in', not 'Experience in')
    m = re.match(r"^(.{8,}?)\s+(?:(?:The|This) [A-Z]?\w+|(?:Choose|Prepare|Providing|Acquire|Create|Discover|Explore|Combining|Realise|Broad|Benefits|"
                 r"Subsidised|Learn|Develop|Design|Gain|Shape|Become|Study) (?!in\b|of\b|and\b|for\b|&)[a-z]\w*|Students can|Cultural and social|"
                 r"Political science, sociology|Digital theology)\b(.+)$", s)
    if m and len(m.group(2).split()) >= 3 and re.search(r"(?i)bachelor|master|mba|diploma|certificate|degree|doctor|\(", m.group(1)):
        s = m.group(1)
    m = re.match(r"^(.{8,}?(?:\)|[A-Za-z]))\s*:\s+((?:Students|Benefits|Subsidised|Design|Learn|Focus on|Discover|Study)\b.{20,})$", s)
    if m:
        s = m.group(1)
    s = re.sub(r"\s+(?:de|en)(?: (?:de|en))? (?:WS|SS)(?: (?:WS|SS))?$", "", s)              # Passau language / semester tail
    # 'Graphic design. Basic course' -> 'Graphic design – Basic course'
    m = re.match(r"^([^.]{6,}?[a-z)])\.\s+([A-Z][^.]{1,70}?)\.?$", s)
    if m and not re.search(r"(?i)universit", m.group(2)):
        s = f"{m.group(1)}{DASH}{m.group(2)}"
    if not re.search(r"\b\w{1,4}\.\w{1,4}\.$", s):                                          # keep the dot of 'M.Sc.' / 'B.A.'
        s = re.sub(r"(?<=[a-z)])\.$", "", s)
    # CAPS words inside brackets: '(BILINGUAL OR ENGLISH)' -> '(Bilingual or English)'; 'Nursing DUAL' -> 'Nursing Dual'
    s = re.sub(r"\(([A-Z]{7,}(?: (?:OR|AND) [A-Z]{5,})*|[A-Z]{5,}(?: (?:OR|AND) [A-Z]{5,})+)\)", lambda x: "(" + " ".join(w.lower() if w in ("OR", "AND") else w.title() for w in x.group(1).split()) + ")", s)
    s = re.sub(r"\bDUAL\b", "Dual", s)
    s = balance(s)
    s = re.sub(r"\s{2,}", " ", s).strip(" ,;:-–/")

    reason = junk2(s, raw, uni)
    return s, reason
