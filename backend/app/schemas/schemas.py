import uuid
from typing import Any, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_serializer,
    model_validator,
)


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- Public content (only safe fields are exposed) ----------

class CountryOut(ORMModel):
    id: uuid.UUID
    name: str
    slug: str
    country_code: str | None = None
    description: str | None = None
    is_popular: bool = False
    universities_count: int | None = None  # published universities in this country (live count)


class SpecializationOut(ORMModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None = None
    is_featured: bool


class SpecializationDetail(SpecializationOut):
    subject_name: str
    subject_slug: str


class StudyLevelOut(ORMModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None = None
    duration: str | None = None
    entry_label: Optional[str] = None
    requirements: Optional[list[str]] = None


class SubjectOut(ORMModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None = None
    icon_key: str | None = None


class SubjectListItem(SubjectOut):
    specializations: list[SpecializationOut]


class EditTarget(BaseModel):
    """Where a block really lives in the CMS, for the Visual Editor (preview requests only)."""

    collection: str
    id: uuid.UUID
    fields: list[str]


class SectionItem(ORMModel):
    """One content item of the Subject Detail page (from subject_sections)."""

    id: uuid.UUID
    title: str
    subtitle: str | None = None
    body: str | None = None  # rich text HTML: the frontend must render it with <RichText>
    url: str | None = None
    is_sponsored: bool = False
    # Blocks built from columns of a parent row (a subject's "about", a country's "visa") have no subject_sections /
    # country_sections row: their `id` is made up. In a preview request `edit` names the real row and fields.
    # Never in the public response: the key is dropped when empty.
    edit: EditTarget | None = None

    @model_serializer(mode="wrap")
    def _omit_empty_edit(self, handler):
        data = handler(self)
        if data.get("edit") is None:
            data.pop("edit", None)
        return data

    @field_validator("url")
    @classmethod
    def allow_safe_url(cls, v: str | None) -> str | None:
        # Editors can type anything: only safe links leave the API.
        if not v:
            return None
        v = v.strip()
        if v.startswith("#") or (v.startswith("/") and not v.startswith("//")):
            return v
        if v.lower().startswith(("https://", "mailto:", "tel:")):
            return v
        return None


class CountrySections(ORMModel):
    """Content blocks of a Study Abroad country page (from country_sections), grouped by block."""

    why: list[SectionItem] = Field(default_factory=list)
    subjects: list[SectionItem] = Field(default_factory=list)
    courses: list[SectionItem] = Field(default_factory=list)
    universities: list[SectionItem] = Field(default_factory=list)
    exams: list[SectionItem] = Field(default_factory=list)
    scholarships: list[SectionItem] = Field(default_factory=list)
    visa: list[SectionItem] = Field(default_factory=list)
    applications: list[SectionItem] = Field(default_factory=list)
    intakes: list[SectionItem] = Field(default_factory=list)
    costs: list[SectionItem] = Field(default_factory=list)
    eligibility: list[SectionItem] = Field(default_factory=list)


class SubjectDetail(SubjectOut):
    specializations: list[SpecializationOut]
    study_levels: list[StudyLevelOut]
    about: SectionItem | None = None
    why: SectionItem | None = None
    advertisement: SectionItem | None = None
    cta: SectionItem | None = None
    industries: list[SectionItem] = Field(default_factory=list)
    companies: list[SectionItem] = Field(default_factory=list)
    courses: list[SectionItem] = Field(default_factory=list)
    destinations: list[SectionItem] = Field(default_factory=list)
    universities: list[SectionItem] = Field(default_factory=list)


class LevelPageSections(ORMModel):
    """Extra content of one Subject + Study Level page (from subject_sections)."""

    about: SectionItem | None = None
    why: SectionItem | None = None
    industries: list[SectionItem] = Field(default_factory=list)
    companies: list[SectionItem] = Field(default_factory=list)
    advertisement: SectionItem | None = None
    cta: SectionItem | None = None
    courses: list[SectionItem] = Field(default_factory=list)
    destinations: list[SectionItem] = Field(default_factory=list)
    universities: list[SectionItem] = Field(default_factory=list)


class PageContentOut(BaseModel):
    page_key: str
    sections: dict[str, dict[str, Any]]
    # {section_key: {content_key: page_content row id}}: lets the Directus Visual Editor open the right row.
    ids: dict[str, dict[str, str]] = {}


# ---------- Enquiries ----------

class EnquiryCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=180)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    preferred_country_id: uuid.UUID | None = None
    planned_intake: str | None = Field(default=None, max_length=100)
    source_page: str | None = Field(default=None, max_length=150)
    website: str | None = None  # honeypot: real users leave this empty

    @model_validator(mode="after")
    def require_contact(self):
        if not self.email and not self.phone:
            raise ValueError("Provide an email or a phone number")
        return self


class EnquiryCreated(BaseModel):
    message: str = "Thank you, we will contact you soon."


# ---------- Universities (the directory at /universities) ----------

def _safe_website(v: str | None) -> str | None:
    """Websites come from spreadsheets: add https:// to a bare domain, drop anything that is not http(s)."""
    if not v:
        return None
    v = v.strip()
    if not v or " " in v:
        return None
    if "://" not in v:
        v = "https://" + v
    return v if v.lower().startswith(("https://", "http://")) else None


class UniversityCard(ORMModel):
    """What a card in the list needs."""

    id: uuid.UUID
    name: str
    slug: str
    acronym: str | None = None
    city: str | None = None
    region: str | None = None
    country_code: str
    country_name: str
    country_slug: str | None = None  # null for territories that have no /study-abroad page
    continent: str
    institution_type: str | None = None
    ownership: str | None = None
    founded_year: int | None = None
    total_students: int | None = None
    international_students: int | None = None
    qs_rank: str | None = None
    qs_year: int | None = None
    website: str | None = None
    courses_total: int = 0  # published courses (list endpoint only)
    has_scholarships: bool = False  # the university's stored official-page text describes scholarships (list endpoint only)

    @field_validator("website")
    @classmethod
    def safe_website(cls, v: str | None) -> str | None:
        return _safe_website(v)


class UniversityOut(UniversityCard):
    """Everything the single-university page shows."""

    name_local: str | None = None
    other_campus_cities: str | None = None
    official_category: str | None = None
    international_students_status: str | None = None
    data_confidence: str | None = None
    needs_verification: bool = False
    sources: str | None = None
    ror_id: str | None = None
    wikidata_id: str | None = None
    official_register_id: str | None = None
    is_popular: bool = False


class UniversityPage(BaseModel):
    items: list[UniversityCard]
    total: int
    page: int
    page_size: int
    pages: int


class FacetCount(BaseModel):
    value: str  # what to send back as the filter
    label: str
    count: int
    code: str | None = None  # country code, for the flag


class UniversityFacets(BaseModel):
    """Options of the filter bar, with how many published universities each has."""

    total: int
    continents: list[FacetCount]
    countries: list[FacetCount]
    types: list[FacetCount]
    ownerships: list[FacetCount]


class InternationalStudentOut(ORMModel):
    """Page content for one (home country, destination country, subject), from international_student."""

    title: str
    meta_title: str | None = None
    intro: str | None = None
    overview: str | None = None
    eligibility_title: str | None = None
    eligibility_body: str | None = None
    specializations_intro: str | None = None
    courses_intro: str | None = None
    courses: list[dict] = Field(default_factory=list)
    universities_intro: str | None = None
    universities: list[dict] = Field(default_factory=list)
    exams_intro: str | None = None
    exams: list[dict] = Field(default_factory=list)
    scholarships_intro: str | None = None
    scholarships: list[dict] = Field(default_factory=list)
    application_title: str | None = None
    application_body: str | None = None
    visa_title: str | None = None
    visa_body: str | None = None
    cost_title: str | None = None
    cost_body: str | None = None
    intakes_intro: str | None = None
    intakes: list[dict] = Field(default_factory=list)
    faq: list[dict] = Field(default_factory=list)
    is_reviewed: bool = False
    # field name -> id of the international_student row that supplied it (only overridden blocks). Lets the Directus
    # Visual Editor open the right row; a block built from templates has no row and is not listed.
    override_ids: dict[str, str] = Field(default_factory=dict)


# ---------- Redirects (applied by the website's middleware) ----------

class RedirectOut(ORMModel):
    from_path: str
    to_path: str
    permanent: bool
    match_children: bool


class CourseCard(BaseModel):
    """One card of /courses: a course of one university at one study level."""

    id: uuid.UUID
    slug: str = ""  # address of the course page: <course name>-<university slug>
    name: str
    duration: str | None = None
    intake: list[str] = []  # month names read from start_dates
    fee: str | None = None  # short fee text of the card (course fee, else the university's fee statement)
    course_url: str | None = None
    study_level: str
    study_level_slug: str
    university_name: str
    university_slug: str
    country_name: str
    country_code: str
    city: str | None = None


class UniversityCourse(BaseModel):
    """One row of the courses table on a university page."""

    id: uuid.UUID
    slug: str = ""
    name: str
    level: str | None = None
    study_level_slug: str = ""  # part of the course page address; "" when the course has no study level
    duration: str | None = None
    intake: list[str] = []
    fee: str | None = None  # text as published: the course's own fee, else the university's fee for that level
    course_url: str | None = None


class UniversitySubjectCourses(BaseModel):
    """A subject matched to this university's courses, with the first courses that matched it."""

    subject: SubjectOut
    total: int
    courses: list[UniversityCourse]
    specializations: dict[str, int] = {}  # specialization slug -> courses of this university in it


class UniversityCourses(BaseModel):
    total: int
    courses: list[UniversityCourse]  # first rows of the courses table
    subjects: list[UniversitySubjectCourses]  # matched subjects, each with its courses


class CoursePage(BaseModel):
    items: list[CourseCard]
    total: int
    page: int
    page_size: int
    pages: int


class CourseSpecialization(BaseModel):
    name: str
    slug: str
    subject_name: str
    subject_slug: str


class CourseContentOut(BaseModel):
    """Page content of a course (course_contents). Fields stay None when the source had nothing."""

    study_level_label: str | None = None
    about: str | None = None
    eligibility: str | None = None
    intakes: str | None = None
    scholarships: str | None = None
    documents: str | None = None
    admission: str | None = None
    verification: str | None = None

    model_config = {"from_attributes": True}


class CourseOut(CourseCard):
    """The page of one course: the card plus everything known about it. Fee texts are exactly as published."""

    name_en: str | None = None
    study_mode: str | None = None
    language_of_instruction: str | None = None
    start_dates: str | None = None
    credits: str | None = None
    entry_requirements: str | None = None
    application_deadline: str | None = None
    source_page_url: str | None = None
    fee_status: str | None = None
    course_fee_text: str | None = None
    course_fee_audience: str | None = None
    course_fee_source_url: str | None = None
    university_fee_text: str | None = None
    university_fee_audience: str | None = None
    university_fee_basis: str | None = None
    university_fee_source_url: str | None = None
    needs_verification: bool = True
    university_website: str | None = None
    country_slug: str | None = None
    specializations: list[CourseSpecialization] = []
    subjects: list[SubjectOut] = []  # subjects the course is matched to (course_subjects)
    content: CourseContentOut | None = None  # about / eligibility / intakes / scholarships / documents / admission


# ---------- Student visa pages (shape = frontend/lib/visa.ts) ----------

class VisaGuideOut(BaseModel):
    """One destination country's visa facts. Missing fields are omitted (the page shows a placeholder for them)."""
    model_config = ConfigDict(extra="allow")


class VisaPairOut(BaseModel):
    """What differs for a student from <home> going to <destination>. Missing fields are omitted."""
    model_config = ConfigDict(extra="allow")


class VisaCountryRow(ORMModel):
    slug: str
    name: str
    last_verified: str | None = None


class VisaHubOut(BaseModel):
    guides_ready: int  # destinations with a published guide
    last_checked: str | None = None  # latest last_verified among them
    countries: list[VisaCountryRow]


# ---------- Study-abroad consultants (shape = frontend/lib/consultants.ts) ----------

class ConsultantOffice(BaseModel):
    area: str = ""
    address: str
    source: str  # both | maps | website | partial | directory
    map: str = ""  # Google Maps listing; "" on cards


class PartnerUniversity(BaseModel):
    name: str
    country: str | None = None


class ConsultantCardOut(BaseModel):
    id: int
    slug: str  # <name>-<id>
    name: str
    state: str
    city: str
    website: str = ""  # "" on cards
    multi: bool
    focus: bool
    destinations: list[str] = []
    offices: list[ConsultantOffice]


class ConsultantOut(ConsultantCardOut):
    """One consultant page. The detail fields are empty until consultant_details is filled (the sections stay hidden)."""
    about: str | None = None
    services: list[str] = []
    partners: list[PartnerUniversity] = []
    coaching: list[str] = []
    gallery: list[str] = []
    source_url: str | None = None
    checked_on: str | None = None


class ConsultantOption(BaseModel):
    value: str
    label: str
    count: int


class ConsultantQueryOut(BaseModel):
    state: str | None = None
    city: str | None = None
    area: str | None = None
    destination: str | None = None
    page: int = 1


class ConsultantSearchOut(BaseModel):
    query: ConsultantQueryOut
    states: list[ConsultantOption]
    cities: list[ConsultantOption]
    areas: list[ConsultantOption]
    destinations: list[ConsultantOption]
    items: list[ConsultantCardOut]
    total: int
    page: int
    pages: int


class ConsultantNameSearchOut(BaseModel):
    items: list[ConsultantCardOut]
    total: int
    page: int
    pages: int


class ConsultantNearbyItem(ConsultantCardOut):
    km: int  # straight line from the visitor to the consultant's city


class ConsultantNearbyOut(BaseModel):
    city: str
    items: list[ConsultantNearbyItem]


class ConsultantStatsOut(BaseModel):
    researched: str | None = None
    consultants: int
    states: int
    cities: int
