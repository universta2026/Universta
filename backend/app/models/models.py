"""
SQLAlchemy 2.0 models for the Abroad Project.

Directus owns CMS authentication, roles, permissions, files, activity and revisions.
This file defines only application tables.

Assumptions:
- PostgreSQL database.
- Directus has already initialized its system collections.
- Directus `directus_users.id` is UUID.
- SQLAlchemy 2.0.
"""

import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Identity,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Table, Column, Uuid


# -------------------------------------------------------------------
# BASE
# -------------------------------------------------------------------

class Base(DeclarativeBase):
    pass

class PageBlocksMixin:
    """Single-item content blocks of one page (Subject page or Subject + Level page).

    Empty title = block not shown on the website.
    """

    about_title: Mapped[Optional[str]] = mapped_column(String(200))
    about_body: Mapped[Optional[str]] = mapped_column(Text)  # rich text HTML

    why_title: Mapped[Optional[str]] = mapped_column(String(200))
    why_body: Mapped[Optional[str]] = mapped_column(Text)  # rich text HTML

    ad_title: Mapped[Optional[str]] = mapped_column(String(200))
    ad_subtitle: Mapped[Optional[str]] = mapped_column(String(200))
    ad_body: Mapped[Optional[str]] = mapped_column(Text)
    ad_url: Mapped[Optional[str]] = mapped_column(String(500))

    cta_title: Mapped[Optional[str]] = mapped_column(String(200))
    cta_subtitle: Mapped[Optional[str]] = mapped_column(String(200))  # button text
    cta_body: Mapped[Optional[str]] = mapped_column(Text)
    cta_url: Mapped[Optional[str]] = mapped_column(String(500))


#Directus

directus_users = Table(
    "directus_users",
    Base.metadata,
    Column("id", Uuid(as_uuid=True), primary_key=True),
    info={"managed_by": "directus"},
)


# -------------------------------------------------------------------
# COUNTRIES
# -------------------------------------------------------------------

class Country(Base):
    __tablename__ = "countries"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(180), unique=True, nullable=False)
    country_code: Mapped[Optional[str]] = mapped_column(String(3))
    description: Mapped[Optional[str]] = mapped_column(Text)

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="draft", server_default="draft"
    )
    display_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    is_popular: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )

    # Scheduling (set by reviewers; a Directus flow publishes / archives when due, see migration l3b8d4e1a7c2)
    publish_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    enquiries: Mapped[list["Enquiry"]] = relationship(back_populates="preferred_country")
    sections: Mapped[list["CountrySection"]] = relationship(
        back_populates="country", cascade="all, delete-orphan"
    )

    # Single-text blocks of the Study Abroad page. Empty title = block not shown.
    # (Multi-item blocks: subjects, courses, universities, exams, scholarships, intakes
    #  live in country_sections.)
    why_title: Mapped[Optional[str]] = mapped_column(String(200))
    why_body: Mapped[Optional[str]] = mapped_column(Text)  # rich text HTML
    visa_title: Mapped[Optional[str]] = mapped_column(String(200))
    visa_body: Mapped[Optional[str]] = mapped_column(Text)
    application_title: Mapped[Optional[str]] = mapped_column(String(200))
    application_body: Mapped[Optional[str]] = mapped_column(Text)
    cost_title: Mapped[Optional[str]] = mapped_column(String(200))
    cost_body: Mapped[Optional[str]] = mapped_column(Text)
    eligibility_title: Mapped[Optional[str]] = mapped_column(String(200))
    eligibility_body: Mapped[Optional[str]] = mapped_column(Text)

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'published', 'archived')",
            name="ck_countries_status",
        ),
        Index("ix_countries_status_display_order", "status", "display_order"),
    )


class CountrySection(Base):
    """One content item on a Study Abroad country page (/study-abroad/<country>).

    Same idea as subject_sections: `section` says which block of the page the item belongs to,
    several rows of the same section make a list (e.g. many universities), one row with a long
    `body` makes a text block (e.g. visa requirements).
    """

    __tablename__ = "country_sections"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    country_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("countries.id", ondelete="CASCADE"),
        nullable=False,
    )
    # why | subject | course | university | exam | scholarship | visa | application | intake | cost | eligibility
    section: Mapped[str] = mapped_column(String(30), nullable=False)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    subtitle: Mapped[Optional[str]] = mapped_column(String(200))
    body: Mapped[Optional[str]] = mapped_column(Text)  # rich text HTML
    url: Mapped[Optional[str]] = mapped_column(String(500))
    is_sponsored: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    # Optional links to existing pages. 'subject' rows link to a subject page (/subjects/<slug>),
    # 'course' rows to a specialization page (/specializations/<slug>). When `url` is empty the
    # API builds the link from these. Not used by university / exam / scholarship / intake rows:
    # those have no tables yet (see backend/TODO_country_tables.md).
    subject_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("subjects.id", ondelete="SET NULL"), nullable=True
    )
    specialization_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("specializations.id", ondelete="SET NULL"), nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="draft", server_default="draft"
    )
    display_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )

    # Scheduling (set by reviewers; a Directus flow publishes / archives when due, see migration l3b8d4e1a7c2)
    publish_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    country: Mapped["Country"] = relationship(back_populates="sections")
    subject: Mapped[Optional["Subject"]] = relationship(foreign_keys=[subject_id])
    specialization: Mapped[Optional["Specialization"]] = relationship(
        foreign_keys=[specialization_id]
    )

    __table_args__ = (
        CheckConstraint(
            "section IN ('why', 'subject', 'course', 'university', 'exam', 'scholarship', 'visa', 'application', 'intake', 'cost', 'eligibility')",
            name="ck_country_sections_section",
        ),
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'published', 'archived')",
            name="ck_country_sections_status",
        ),
        Index(
            "ix_country_sections_country_section_status_order",
            "country_id",
            "section",
            "status",
            "display_order",
        ),
    )


# -------------------------------------------------------------------
# SUBJECTS
# -------------------------------------------------------------------

class Subject(PageBlocksMixin, Base):
    __tablename__ = "subjects"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(180), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    icon_key: Mapped[Optional[str]] = mapped_column(String(100))

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="draft", server_default="draft"
    )
    display_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )

    # These UUIDs reference Directus system users.
    # Directus must have been initialized before creating these FK constraints.
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("directus_users.id", ondelete="SET NULL"),
    )
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("directus_users.id", ondelete="SET NULL"),
    )
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("directus_users.id", ondelete="SET NULL"),
    )

    # Scheduling (set by reviewers; a Directus flow publishes / archives when due, see migration l3b8d4e1a7c2)
    publish_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    specializations: Mapped[list["Specialization"]] = relationship(
        back_populates="subject", cascade="all, delete-orphan"
    )
    study_level_links: Mapped[list["SubjectStudyLevel"]] = relationship(
        back_populates="subject", cascade="all, delete-orphan"
    )
    popular_searches: Mapped[list["PopularSearch"]] = relationship(
        back_populates="subject"
    )
    sections: Mapped[list["SubjectSection"]] = relationship(
        back_populates="subject", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'published', 'archived')",
            name="ck_subjects_status",
        ),
        Index("ix_subjects_status_display_order", "status", "display_order"),
    )


# -------------------------------------------------------------------
# SPECIALIZATIONS
# -------------------------------------------------------------------

class Specialization(Base):
    __tablename__ = "specializations"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    subject_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(String(180), nullable=False)
    slug: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    is_featured: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="draft", server_default="draft"
    )
    display_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )

    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("directus_users.id", ondelete="SET NULL")
    )
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("directus_users.id", ondelete="SET NULL")
    )
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("directus_users.id", ondelete="SET NULL")
    )

    # Scheduling (set by reviewers; a Directus flow publishes / archives when due, see migration l3b8d4e1a7c2)
    publish_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    subject: Mapped["Subject"] = relationship(back_populates="specializations")
    popular_searches: Mapped[list["PopularSearch"]] = relationship(
        back_populates="specialization"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'published', 'archived')",
            name="ck_specializations_status",
        ),
        Index(
            "ix_specializations_subject_status_order",
            "subject_id",
            "status",
            "display_order",
        ),
    )


# -------------------------------------------------------------------
# STUDY LEVELS
# -------------------------------------------------------------------

class StudyLevel(Base):
    __tablename__ = "study_levels"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    # Adding  these two new columns --> 11/09/2026  9:07 AM
    entry_label: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    requirements: Mapped[Optional[list[str]]] = mapped_column(JSONB, nullable=True)
    slug: Mapped[str] = mapped_column(String(180), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    duration: Mapped[Optional[str]] = mapped_column(String(100))

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="draft", server_default="draft"
    )
    display_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    subject_links: Mapped[list["SubjectStudyLevel"]] = relationship(
        back_populates="study_level", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'published', 'archived')",
            name="ck_study_levels_status",
        ),
        Index("ix_study_levels_status_display_order", "status", "display_order"),
    )


# -------------------------------------------------------------------
# SUBJECT <-> STUDY LEVEL (MANY-TO-MANY)
# Uses a single UUID PK for Directus compatibility.
# -------------------------------------------------------------------

class SubjectStudyLevel(PageBlocksMixin, Base):
    __tablename__ = "subject_study_levels"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    subject_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
    )
    study_level_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("study_levels.id", ondelete="CASCADE"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    subject: Mapped["Subject"] = relationship(back_populates="study_level_links")
    study_level: Mapped["StudyLevel"] = relationship(back_populates="subject_links")

    __table_args__ = (
        UniqueConstraint(
            "subject_id", "study_level_id", name="uq_subject_study_level"
        ),
    )


# -------------------------------------------------------------------
# SUBJECT SECTIONS
# Extra content blocks for the Subject Detail page. One row = one item
# (one "why" block, one industry, one company, one course, ...).
# Editors manage them from the subject screen in Directus.
# -------------------------------------------------------------------

class SubjectSection(Base):
    __tablename__ = "subject_sections"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    subject_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
    )
    # Empty = shown on the subject page. Set = shown only on that study-level page
    # of the subject (e.g. Engineering + Bachelors).
    study_level_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("study_levels.id", ondelete="CASCADE"),
        nullable=True,
    )
    # Set = shown only on that specialization's page (e.g. Civil Engineering).
    specialization_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("specializations.id", ondelete="CASCADE"),
        nullable=True,
    )
    # Empty = generic content for every visitor. Set = shown instead of the generic block
    # of the same type when the visitor comes from that country's page (?country=<slug>).
    country_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("countries.id", ondelete="CASCADE"),
        nullable=True,
    )
    # about | why | industry | company | advertisement | cta | course | destination | university
    section: Mapped[str] = mapped_column(String(30), nullable=False)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    subtitle: Mapped[Optional[str]] = mapped_column(String(200))
    body: Mapped[Optional[str]] = mapped_column(Text)  # rich text HTML
    url: Mapped[Optional[str]] = mapped_column(String(500))
    is_sponsored: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="draft", server_default="draft"
    )
    display_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )

    # Scheduling (set by reviewers; a Directus flow publishes / archives when due, see migration l3b8d4e1a7c2)
    publish_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    subject: Mapped["Subject"] = relationship(back_populates="sections")

    __table_args__ = (
        CheckConstraint(
            "section IN ('about', 'why', 'industry', 'company', 'advertisement', 'cta', 'course', 'destination', 'university')",
            name="ck_subject_sections_section",
        ),
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'published', 'archived')",
            name="ck_subject_sections_status",
        ),
        Index(
            "ix_subject_sections_subject_section_status_order",
            "subject_id",
            "study_level_id",
            "section",
            "status",
            "display_order",
        ),
    )


# -------------------------------------------------------------------
# POPULAR SEARCHES
# -------------------------------------------------------------------

class PopularSearch(Base):
    __tablename__ = "popular_searches"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    label: Mapped[str] = mapped_column(String(180), nullable=False)
    target_type: Mapped[str] = mapped_column(String(30), nullable=False)

    subject_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE")
    )
    specialization_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("specializations.id", ondelete="CASCADE"),
    )

    display_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    subject: Mapped[Optional["Subject"]] = relationship(
        back_populates="popular_searches"
    )
    specialization: Mapped[Optional["Specialization"]] = relationship(
        back_populates="popular_searches"
    )

    __table_args__ = (
        CheckConstraint(
            "target_type IN ('subject', 'specialization')",
            name="ck_popular_searches_target_type",
        ),
        CheckConstraint(
            """
            (target_type = 'subject'
                AND subject_id IS NOT NULL
                AND specialization_id IS NULL)
            OR
            (target_type = 'specialization'
                AND specialization_id IS NOT NULL
                AND subject_id IS NULL)
            """,
            name="ck_popular_searches_target_reference",
        ),
        Index("ix_popular_searches_active_order", "is_active", "display_order"),
    )


# -------------------------------------------------------------------
# PAGE CONTENT
# -------------------------------------------------------------------

class PageContent(Base):
    __tablename__ = "page_content"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    page_key: Mapped[str] = mapped_column(String(100), nullable=False)
    section_key: Mapped[str] = mapped_column(String(100), nullable=False)
    content_key: Mapped[str] = mapped_column(String(100), nullable=False)

    content_value: Mapped[Optional[str]] = mapped_column(Text)  # plain text (was JSONB; see migration j1f8b6c2e5a9)

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="draft", server_default="draft"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "page_key",
            "section_key",
            "content_key",
            name="uq_page_section_content",
        ),
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'published', 'archived')",
            name="ck_page_content_status",
        ),
    )


# -------------------------------------------------------------------
# UNIVERSITIES (data only for now; no pages yet)
# -------------------------------------------------------------------

university_subjects = Table(
    "university_subjects", Base.metadata,
    Column("id", Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()),
    Column("university_id", Uuid(as_uuid=True), ForeignKey("universities.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("subject_id", Uuid(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    UniqueConstraint("university_id", "subject_id", name="uq_university_subjects_pair"),
)
university_specializations = Table(
    "university_specializations", Base.metadata,
    Column("id", Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()),
    Column("university_id", Uuid(as_uuid=True), ForeignKey("universities.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("specialization_id", Uuid(as_uuid=True), ForeignKey("specializations.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    UniqueConstraint("university_id", "specialization_id", name="uq_university_specializations_pair"),
)
university_study_levels = Table(
    "university_study_levels", Base.metadata,
    Column("id", Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()),
    Column("university_id", Uuid(as_uuid=True), ForeignKey("universities.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("study_level_id", Uuid(as_uuid=True), ForeignKey("study_levels.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    UniqueConstraint("university_id", "study_level_id", name="uq_university_study_levels_pair"),
)


class University(Base):
    __tablename__ = "universities"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    # null for territories that are not in `countries` (Hong Kong, Puerto Rico ...)
    country_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("countries.id", ondelete="SET NULL"), index=True
    )
    country_code: Mapped[str] = mapped_column(String(3), nullable=False, index=True)
    country_name: Mapped[str] = mapped_column(String(150), nullable=False)
    continent: Mapped[str] = mapped_column(String(30), nullable=False)

    name: Mapped[str] = mapped_column(String(400), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(450), unique=True, nullable=False)
    name_local: Mapped[Optional[str]] = mapped_column(String(400))
    acronym: Mapped[Optional[str]] = mapped_column(String(100))

    city: Mapped[Optional[str]] = mapped_column(String(200), index=True)
    region: Mapped[Optional[str]] = mapped_column(String(200))
    other_campus_cities: Mapped[Optional[str]] = mapped_column(Text)

    institution_type: Mapped[Optional[str]] = mapped_column(String(120), index=True)
    official_category: Mapped[Optional[str]] = mapped_column(String(200))
    ownership: Mapped[Optional[str]] = mapped_column(String(30))
    founded_year: Mapped[Optional[int]] = mapped_column(Integer)
    website: Mapped[Optional[str]] = mapped_column(String(500))

    total_students: Mapped[Optional[int]] = mapped_column(Integer)
    international_students: Mapped[Optional[int]] = mapped_column(Integer)
    international_students_status: Mapped[Optional[str]] = mapped_column(String(200))

    # QS World University Rankings: "4", "=2" is stored as "2"; unranked-band entries keep the band, e.g. "801-850", "1401+"
    qs_rank: Mapped[Optional[str]] = mapped_column(String(20))
    qs_year: Mapped[Optional[int]] = mapped_column(Integer)
    qs_source: Mapped[Optional[str]] = mapped_column(String(200))

    data_confidence: Mapped[Optional[str]] = mapped_column(String(20))
    needs_verification: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    sources: Mapped[Optional[str]] = mapped_column(String(300))
    ror_id: Mapped[Optional[str]] = mapped_column(String(40))
    wikidata_id: Mapped[Optional[str]] = mapped_column(String(40))
    official_register_id: Mapped[Optional[str]] = mapped_column(String(100))

    status: Mapped[str] = mapped_column(String(30), nullable=False, default="draft", server_default="draft")
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    is_popular: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    # Scheduling (set by reviewers; a Directus flow publishes / archives when due, see migration l3b8d4e1a7c2)
    publish_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    country: Mapped[Optional["Country"]] = relationship()
    subjects: Mapped[list["Subject"]] = relationship(secondary=university_subjects)
    specializations: Mapped[list["Specialization"]] = relationship(secondary=university_specializations)
    study_levels: Mapped[list["StudyLevel"]] = relationship(secondary=university_study_levels)


# -------------------------------------------------------------------
# COURSES (crawled from official university sites; see oceania_courses_etl / europe_courses_etl)
# -------------------------------------------------------------------

course_subjects = Table(
    "course_subjects", Base.metadata,
    Column("id", Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()),
    Column("course_id", Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("subject_id", Uuid(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    UniqueConstraint("course_id", "subject_id", name="uq_course_subjects_pair"),
)
course_specializations = Table(
    "course_specializations", Base.metadata,
    Column("id", Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid()),
    Column("course_id", Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("specialization_id", Uuid(as_uuid=True), ForeignKey("specializations.id", ondelete="CASCADE"), nullable=False, index=True),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    UniqueConstraint("course_id", "specialization_id", name="uq_course_specializations_pair"),
)


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    university_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("universities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    country_code: Mapped[str] = mapped_column(String(3), nullable=False, index=True)   # copied from the university

    # --- identity -------------------------------------------------
    name: Mapped[str] = mapped_column(String(500), nullable=False, index=True)          # exactly as printed by the university
    name_en: Mapped[Optional[str]] = mapped_column(String(500))                          # English translation when the original is not English
    level: Mapped[Optional[str]] = mapped_column(String(40), index=True)                 # Bachelor / Master / Doctorate / Diploma ... (read from the wording)
    course_url: Mapped[Optional[str]] = mapped_column(Text)                              # official course page
    source_page_url: Mapped[Optional[str]] = mapped_column(Text)                         # page the name was read from

    # --- details not collected yet (kept nullable so a later crawl can fill them) ----
    duration: Mapped[Optional[str]] = mapped_column(String(100))
    study_mode: Mapped[Optional[str]] = mapped_column(String(60))                        # full-time / part-time / online
    language_of_instruction: Mapped[Optional[str]] = mapped_column(String(100))
    start_dates: Mapped[Optional[str]] = mapped_column(String(300))
    credits: Mapped[Optional[str]] = mapped_column(String(60))
    entry_requirements: Mapped[Optional[str]] = mapped_column(Text)
    application_deadline: Mapped[Optional[str]] = mapped_column(String(200))

    # --- subject matching (links are in course_subjects / course_specializations) ----
    matched_subjects_text: Mapped[Optional[str]] = mapped_column(Text)
    matched_specializations_text: Mapped[Optional[str]] = mapped_column(Text)            # "Subject > Specialization; ..."
    match_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    match_basis: Mapped[Optional[str]] = mapped_column(String(300))
    match_note: Mapped[Optional[str]] = mapped_column(String(300))

    # --- fees (text exactly as published; nothing converted or averaged) ----
    fee_status: Mapped[Optional[str]] = mapped_column(String(120), index=True)
    course_fee_text: Mapped[Optional[str]] = mapped_column(Text)                         # printed on the course's own official page
    course_fee_audience: Mapped[Optional[str]] = mapped_column(String(120))
    course_fee_source_url: Mapped[Optional[str]] = mapped_column(Text)
    university_fee_text: Mapped[Optional[str]] = mapped_column(Text)                     # university-level fee info for this level
    university_fee_audience: Mapped[Optional[str]] = mapped_column(String(120))
    university_fee_basis: Mapped[Optional[str]] = mapped_column(String(300))             # official / web estimate (+ evidence caveat)
    university_fee_source_url: Mapped[Optional[str]] = mapped_column(Text)

    # --- provenance / quality ----------------------------------------
    extraction_method: Mapped[Optional[str]] = mapped_column(String(60))
    source_evidence: Mapped[Optional[str]] = mapped_column(Text)                         # raw page text the name was taken from
    website_crawled: Mapped[Optional[str]] = mapped_column(String(500))
    website_source: Mapped[Optional[str]] = mapped_column(Text)                          # "database" or "web search: <evidence>"
    crawl_batch: Mapped[Optional[int]] = mapped_column(Integer)
    crawled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    data_confidence: Mapped[Optional[str]] = mapped_column(String(20))
    needs_verification: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    dedupe_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)    # sha1(university_id|name|level|course_url)

    status: Mapped[str] = mapped_column(String(30), nullable=False, default="draft", server_default="draft")
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    university: Mapped["University"] = relationship()
    subjects: Mapped[list["Subject"]] = relationship(secondary=course_subjects)
    specializations: Mapped[list["Specialization"]] = relationship(secondary=course_specializations)
    content: Mapped[Optional["CourseContent"]] = relationship(back_populates="course", uselist=False)

    __table_args__ = (Index("ix_courses_university_level", "university_id", "level"),)


class CourseContent(Base):
    """Page content for a course (about / eligibility / intakes ...); one row per course."""
    __tablename__ = "course_contents"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    study_level_label: Mapped[Optional[str]] = mapped_column(String(200))
    about: Mapped[Optional[str]] = mapped_column(Text)
    eligibility: Mapped[Optional[str]] = mapped_column(Text)
    intakes: Mapped[Optional[str]] = mapped_column(Text)
    scholarships: Mapped[Optional[str]] = mapped_column(Text)
    documents: Mapped[Optional[str]] = mapped_column(Text)
    admission: Mapped[Optional[str]] = mapped_column(Text)
    verification: Mapped[Optional[str]] = mapped_column(String(200))
    field_sources: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    course: Mapped["Course"] = relationship(back_populates="content")


# -------------------------------------------------------------------
# STUDENT VISA PAGES  (/visa/<country>, /visa/<country>/<home>)
# -------------------------------------------------------------------

class VisaGuide(Base):
    """Student-visa facts for one destination country (one row per country). Field list: docs/visa-data-needed.md,
    code contract: frontend/lib/visa.ts (VisaGuide). Amounts are written as the authority prints them, with the currency.
    Empty column = that box shows a placeholder on the page. List columns are JSONB arrays shaped as noted."""

    __tablename__ = "visa_guides"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    country_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("countries.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )

    # Facts strip
    visa_name: Mapped[Optional[str]] = mapped_column(String(200))
    code: Mapped[Optional[str]] = mapped_column(String(100))
    authority: Mapped[Optional[str]] = mapped_column(String(200))
    authority_url: Mapped[Optional[str]] = mapped_column(String(500))
    portal: Mapped[Optional[str]] = mapped_column(String(200))
    last_verified: Mapped[Optional[date]] = mapped_column(Date)
    validity: Mapped[Optional[str]] = mapped_column(String(300))
    fee_amount: Mapped[Optional[str]] = mapped_column(String(200))
    fee_note: Mapped[Optional[str]] = mapped_column(String(300))
    processing_range: Mapped[Optional[str]] = mapped_column(String(200))
    processing_note: Mapped[Optional[str]] = mapped_column(String(300))
    funds_amount: Mapped[Optional[str]] = mapped_column(String(200))
    funds_note: Mapped[Optional[str]] = mapped_column(String(300))
    work_hours: Mapped[Optional[str]] = mapped_column(String(200))
    work_note: Mapped[Optional[str]] = mapped_column(String(300))
    interview: Mapped[Optional[str]] = mapped_column(String(300))
    biometrics: Mapped[Optional[str]] = mapped_column(String(300))
    health_cover: Mapped[Optional[str]] = mapped_column(String(500))
    english: Mapped[Optional[str]] = mapped_column(String(500))
    post_study: Mapped[Optional[str]] = mapped_column(String(300))

    # What you can do on this visa
    can_do_study: Mapped[Optional[str]] = mapped_column(Text)
    can_do_stay: Mapped[Optional[str]] = mapped_column(Text)
    can_do_work: Mapped[Optional[str]] = mapped_column(Text)
    can_do_family: Mapped[Optional[str]] = mapped_column(Text)

    # Lists (JSONB arrays)
    updates: Mapped[Optional[list]] = mapped_column(JSONB)  # [{date, text}], newest first
    types: Mapped[Optional[list]] = mapped_column(JSONB)  # [{name, code, for, validity}]
    eligibility: Mapped[Optional[list]] = mapped_column(JSONB)  # [text]
    documents: Mapped[Optional[list]] = mapped_column(JSONB)  # [{type, document, note}]
    steps: Mapped[Optional[list]] = mapped_column(JSONB)  # [{title, text, time}] in order
    fees: Mapped[Optional[list]] = mapped_column(JSONB)  # [{item, amount, note}]
    processing_by_level: Mapped[Optional[list]] = mapped_column(JSONB)  # [{level, time}]
    work_rules: Mapped[Optional[list]] = mapped_column(JSONB)  # [text]
    post_study_options: Mapped[Optional[list]] = mapped_column(JSONB)  # [{name, duration, note}]
    faq: Mapped[Optional[list]] = mapped_column(JSONB)  # [{q, a}]
    links: Mapped[Optional[list]] = mapped_column(JSONB)  # [{label, url}] official sources

    is_reviewed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="draft", server_default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    __table_args__ = (
        CheckConstraint("status IN ('draft', 'pending_review', 'published', 'archived')", name="ck_visa_guides_status"),
    )


class VisaPair(Base):
    """What differs for a student from <home> going to <destination> (one row per destination + home country).
    Everything else on the page is read from the destination's VisaGuide. Code contract: frontend/lib/visa.ts (VisaPair)."""

    __tablename__ = "visa_pairs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    destination_country_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("countries.id", ondelete="CASCADE"), nullable=False
    )
    home_country_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("countries.id", ondelete="CASCADE"), nullable=False
    )

    last_verified: Mapped[Optional[date]] = mapped_column(Date)
    currency: Mapped[Optional[str]] = mapped_column(String(10))  # home currency code, "INR"
    fee_home: Mapped[Optional[str]] = mapped_column(String(200))
    funds_home: Mapped[Optional[str]] = mapped_column(String(200))
    apply_route: Mapped[Optional[str]] = mapped_column(Text)
    processing_home: Mapped[Optional[str]] = mapped_column(Text)

    apply_at: Mapped[Optional[list]] = mapped_column(JSONB)  # [{city, place, what}]
    extra_documents: Mapped[Optional[list]] = mapped_column(JSONB)  # [{type, document, note}]
    money: Mapped[Optional[list]] = mapped_column(JSONB)  # [{item, destination_amount, home_amount, note}]
    checks: Mapped[Optional[list]] = mapped_column(JSONB)  # [{title, text}]
    refusal_reasons: Mapped[Optional[list]] = mapped_column(JSONB)  # [text]
    faq: Mapped[Optional[list]] = mapped_column(JSONB)  # [{q, a}]

    is_reviewed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="draft", server_default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint("destination_country_id", "home_country_id", name="uq_visa_pairs_destination_home"),
        CheckConstraint("home_country_id <> destination_country_id", name="ck_visa_pairs_home_not_destination"),
        CheckConstraint("status IN ('draft', 'pending_review', 'published', 'archived')", name="ck_visa_pairs_status"),
        Index("ix_visa_pairs_home", "home_country_id"),
    )


# -------------------------------------------------------------------
# ENQUIRIES
# -------------------------------------------------------------------

class Enquiry(Base):
    __tablename__ = "enquiries"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    full_name: Mapped[str] = mapped_column(String(180), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(255))
    phone: Mapped[Optional[str]] = mapped_column(String(30))

    preferred_country_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("countries.id", ondelete="SET NULL")
    )
    planned_intake: Mapped[Optional[str]] = mapped_column(String(100))

    source_page: Mapped[Optional[str]] = mapped_column(String(150))
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="new", server_default="new"
    )

    # Directus employee assigned to handle this enquiry.
    assigned_to: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("directus_users.id", ondelete="SET NULL")
    )
    internal_notes: Mapped[Optional[str]] = mapped_column(Text)

    # Set by the scheduled Directus flow once the team was told about this enquiry (see migration k2a9c7d3f6b1).
    notified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    # Set once the team was reminded that this enquiry stayed "new" for too long (flow "Stale enquiries").
    sla_alerted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    preferred_country: Mapped[Optional["Country"]] = relationship(
        back_populates="enquiries"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('new', 'contacted', 'in_progress', 'closed')",
            name="ck_enquiries_status",
        ),
        Index("ix_enquiries_status_created_at", "status", "created_at"),
        Index("ix_enquiries_assigned_to", "assigned_to"),
    )


# -------------------------------------------------------------------
# INTERNATIONAL STUDENT PAGES
# -------------------------------------------------------------------

class InternationalStudent(Base):
    """Reviewed overrides for "Study <subject> in <destination> for students from <home country>".

    The page itself is built on request (app/services/international_pages.py) from the destination's own content
    plus wording templates. A row here exists only where an editor wrote real facts: every column that is filled
    replaces that block of the built page, every empty column keeps the built one.
    `subject_id` empty = applies to every subject (visa rules rarely depend on the subject).
    List blocks (courses ... faq) are JSONB arrays of {"title", "subtitle", "body", "url"} (faq: {"q", "a"}); text blocks hold HTML.
    Served inside /api/international-student/<destination>/<subject>/<home>.
    """

    __tablename__ = "international_student"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    home_country_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("countries.id", ondelete="CASCADE"), nullable=False
    )
    destination_country_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("countries.id", ondelete="CASCADE"), nullable=False
    )
    subject_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE"), nullable=True
    )

    # Page head
    title: Mapped[Optional[str]] = mapped_column(String(300))  # "Study Engineering in Canada for students from India"
    meta_title: Mapped[Optional[str]] = mapped_column(String(300))
    intro: Mapped[Optional[str]] = mapped_column(Text)  # lead under the title
    overview: Mapped[Optional[str]] = mapped_column(Text)  # HTML

    # Sections of the page, in page order
    eligibility_title: Mapped[Optional[str]] = mapped_column(String(300))
    eligibility_body: Mapped[Optional[str]] = mapped_column(Text)
    specializations_intro: Mapped[Optional[str]] = mapped_column(Text)
    courses_intro: Mapped[Optional[str]] = mapped_column(Text)
    courses: Mapped[Optional[list]] = mapped_column(JSONB)
    universities_intro: Mapped[Optional[str]] = mapped_column(Text)
    universities: Mapped[Optional[list]] = mapped_column(JSONB)
    exams_intro: Mapped[Optional[str]] = mapped_column(Text)
    exams: Mapped[Optional[list]] = mapped_column(JSONB)
    scholarships_intro: Mapped[Optional[str]] = mapped_column(Text)
    scholarships: Mapped[Optional[list]] = mapped_column(JSONB)
    application_title: Mapped[Optional[str]] = mapped_column(String(300))
    application_body: Mapped[Optional[str]] = mapped_column(Text)
    visa_title: Mapped[Optional[str]] = mapped_column(String(300))
    visa_body: Mapped[Optional[str]] = mapped_column(Text)
    cost_title: Mapped[Optional[str]] = mapped_column(String(300))
    cost_body: Mapped[Optional[str]] = mapped_column(Text)
    intakes_intro: Mapped[Optional[str]] = mapped_column(Text)
    intakes: Mapped[Optional[list]] = mapped_column(JSONB)
    faq: Mapped[Optional[list]] = mapped_column(JSONB)

    # Generated drafts start unreviewed: an editor ticks this once the facts are checked.
    is_reviewed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="published", server_default="published")

    # Scheduling (set by reviewers; a Directus flow publishes / archives when due, see migration l3b8d4e1a7c2)
    publish_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    __table_args__ = (
        Index(
            "uq_international_student_override",
            "destination_country_id",
            "home_country_id",
            text("coalesce(subject_id, '00000000-0000-0000-0000-000000000000'::uuid)"),
            unique=True,
        ),
        CheckConstraint("home_country_id <> destination_country_id", name="ck_international_student_home_not_destination"),
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'published', 'archived')",
            name="ck_international_student_status",
        ),
        Index("ix_international_student_home", "home_country_id"),
    )


class Redirect(Base):
    """Old path -> new path. Created by a Directus flow when a slug changes, or by a reviewer. Applied by the site's middleware."""

    __tablename__ = "redirects"
    __table_args__ = (
        UniqueConstraint("from_path", name="uq_redirects_from_path"),
        CheckConstraint("source IN ('manual', 'auto')", name="ck_redirects_source"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_path: Mapped[str] = mapped_column(String(500), nullable=False)
    to_path: Mapped[str] = mapped_column(String(500), nullable=False)
    permanent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=text("true"))
    # also redirect everything below from_path: /subjects/old/bachelors -> /subjects/new/bachelors
    match_children: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=text("true"))
    source: Mapped[str] = mapped_column(String(20), nullable=False, default="manual", server_default="manual")
    note: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


# -------------------------------------------------------------------
# STUDY-ABROAD CONSULTANTS (/consultants)
# -------------------------------------------------------------------

class Consultant(Base):
    """One office of a study-abroad consultant in India (one row per office, so names repeat). Loaded from the state
    directories and data/consultant_details_template.xlsx by scripts/loaders/load_consultants.py.
    id = the template's Listing ID; the page URL is /consultants/<slug(name)>-<id>, so it survives a rename.
    Phones and email are kept for the team and are never sent by the API (the site shows Universta's number)."""

    __tablename__ = "consultants"

    id: Mapped[int] = mapped_column(Integer, Identity(always=False), primary_key=True)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    city: Mapped[str] = mapped_column(String(150), nullable=False)
    area: Mapped[Optional[str]] = mapped_column(String(200))  # local area / landmark inside the city
    address: Mapped[str] = mapped_column(Text, nullable=False)
    district: Mapped[Optional[str]] = mapped_column(String(150))
    pincode: Mapped[Optional[str]] = mapped_column(String(20))
    latitude: Mapped[Optional[float]] = mapped_column(Float)  # of the city, for "consultants near you"
    longitude: Mapped[Optional[float]] = mapped_column(Float)
    website: Mapped[Optional[str]] = mapped_column(String(500))
    map_url: Mapped[Optional[str]] = mapped_column(String(500))  # Google Maps listing
    email: Mapped[Optional[str]] = mapped_column(String(300))  # internal
    phones: Mapped[Optional[list]] = mapped_column(JSONB)  # internal: [text]
    has_branches: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))
    study_abroad_confirmed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))
    # where the office was found: both (website + Google Maps), maps, website, partial, directory
    found_in: Mapped[str] = mapped_column(String(20), nullable=False, default="directory", server_default="directory")
    directory_source_url: Mapped[Optional[str]] = mapped_column(String(1000))
    researched_on: Mapped[Optional[date]] = mapped_column(Date)

    status: Mapped[str] = mapped_column(String(30), nullable=False, default="draft", server_default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    details: Mapped[Optional["ConsultantDetails"]] = relationship(back_populates="consultant", uselist=False)

    __table_args__ = (
        CheckConstraint("status IN ('draft', 'pending_review', 'published', 'archived')", name="ck_consultants_status"),
        CheckConstraint("found_in IN ('both', 'maps', 'website', 'partial', 'directory')", name="ck_consultants_found_in"),
        Index("ix_consultants_state_city", "state", "city"),
    )


class ConsultantDetails(Base):
    """What a consultant offers (one row per consultant): the editable columns of data/consultant_details_template.xlsx.
    Empty column = that section is hidden on the consultant's page. List columns are JSONB arrays shaped as noted."""

    __tablename__ = "consultant_details"

    consultant_id: Mapped[int] = mapped_column(Integer, ForeignKey("consultants.id", ondelete="CASCADE"), primary_key=True)
    destinations: Mapped[Optional[list]] = mapped_column(JSONB)  # [country name]
    about: Mapped[Optional[str]] = mapped_column(Text)  # plain text, 2 to 4 sentences
    services: Mapped[Optional[list]] = mapped_column(JSONB)  # [text], fixed words (see the template)
    partner_universities: Mapped[Optional[list]] = mapped_column(JSONB)  # [{name, country}]
    coaching: Mapped[Optional[list]] = mapped_column(JSONB)  # [test or language]
    gallery: Mapped[Optional[list]] = mapped_column(JSONB)  # [https URL]
    source_url: Mapped[Optional[str]] = mapped_column(String(1000))
    checked_on: Mapped[Optional[date]] = mapped_column(Date)

    status: Mapped[str] = mapped_column(String(30), nullable=False, default="draft", server_default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    consultant: Mapped["Consultant"] = relationship(back_populates="details")

    __table_args__ = (
        CheckConstraint("status IN ('draft', 'pending_review', 'published', 'archived')", name="ck_consultant_details_status"),
    )


# -------------------------------------------------------------------
# STUDY-ABROAD EXAMS (/exams and /exams/<slug>)
# Loaded from data/exams_data.xlsx by backend/dev/scripts/loaders/load_exams.py. The sheet's 28 tables are kept as 5: lists that are
# only ever read whole for one exam (or one section) are JSONB arrays, in page order, with the sheet's column names as
# keys. Prices, times and scores are text on purpose (ranges, "About ..."). NULL / empty = not confirmed: the page shows
# "Not available", so never fill one by guessing.
# -------------------------------------------------------------------

class ExamCategory(Base):
    """The six groups of exams (tabs and headings on /exams)."""

    __tablename__ = "exam_categories"

    id: Mapped[str] = mapped_column(String(30), primary_key=True)  # used in the address: /exams#<id>
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
    tab_label: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    intro: Mapped[str] = mapped_column(Text, nullable=False)


class ExamPlace(Base):
    """A country or territory for "search by country": the languages its universities ask for and its entrance exam.
    name is spelled as in countries.name where the country exists there."""

    __tablename__ = "exam_places"

    name: Mapped[str] = mapped_column(String(120), primary_key=True)
    languages: Mapped[str] = mapped_column(Text, nullable=False)
    entrance: Mapped[Optional[str]] = mapped_column(Text)


class Exam(Base):
    """One exam: its card on /exams and the top of /exams/<slug>, plus the lists of its page sections."""

    __tablename__ = "exams"

    slug: Mapped[str] = mapped_column(String(60), primary_key=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(255))  # kept for reference, not shown now
    category_id: Mapped[str] = mapped_column(String(30), ForeignKey("exam_categories.id"), nullable=False, index=True)
    language: Mapped[Optional[str]] = mapped_column(String(40))  # only for tests of a language other than English
    used_for: Mapped[str] = mapped_column(Text, nullable=False)
    used_in_more_places: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))
    run_by: Mapped[Optional[str]] = mapped_column(String(255))
    about: Mapped[Optional[str]] = mapped_column(Text)
    duration: Mapped[Optional[str]] = mapped_column(String(255))
    fee_usd: Mapped[str] = mapped_column(String(255), nullable=False)
    validity: Mapped[Optional[str]] = mapped_column(String(255))
    official_url: Mapped[Optional[str]] = mapped_column(Text)
    schedule_note: Mapped[str] = mapped_column(Text, nullable=False)
    ways_note: Mapped[Optional[str]] = mapped_column(Text)
    fees_intro: Mapped[str] = mapped_column(Text, nullable=False)
    fees_note: Mapped[str] = mapped_column(Text, nullable=False)
    extra_fees_note: Mapped[Optional[str]] = mapped_column(Text)
    details_checked_on: Mapped[str] = mapped_column(String(255), nullable=False)

    # page lists, each a JSONB array of objects in page order (one-column lists too: [{"text": ...}])
    intro: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{text}] paragraphs
    need: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{situation, answer}]
    versions: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{name, who, differs}]
    schedule: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{section, time_text, work}]
    ways: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{name, where_text, how, results}]
    test_day: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{text}] tips
    fees: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{what, local_price, usd_price}]
    extra_fees: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{what, when_needed, price}]
    score_steps: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{title, text}]
    # [{title, intro, note, heads: [text], rows: [[text]]}]
    score_tables: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    levels: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{score, level, meaning}]
    targets: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{where_text, score, detail, source_url}]
    after_result: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{title, text}]
    booking_steps: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{title, text}]
    faq: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{question, answer}]
    sources: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # internal: [{url}], never returned

    status: Mapped[str] = mapped_column(String(30), nullable=False, default="draft", server_default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    __table_args__ = (
        CheckConstraint("status IN ('draft', 'pending_review', 'published', 'archived')", name="ck_exams_status"),
    )


class ExamPlaceMap(Base):
    """Where an exam is used (exam page "Where it is used" and /exams search by country).
    id is a plain primary key because Directus cannot edit tables with a composite one; the pair is unique."""

    __tablename__ = "exam_place_map"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    exam_slug: Mapped[str] = mapped_column(String(60), ForeignKey("exams.slug", ondelete="CASCADE"), nullable=False)
    place_name: Mapped[str] = mapped_column(
        String(120), ForeignKey("exam_places.name", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True
    )
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)  # order on the exam page (the sheet's row order)

    __table_args__ = (UniqueConstraint("exam_slug", "place_name", name="uq_exam_place_map_pair"),)


class ExamSection(Base):
    """One section (paper) of an exam: a tab of the exam page's Syllabus. Its lists are JSONB arrays in page order.
    id is a plain primary key because Directus cannot edit tables with a composite one; (exam_slug, section_id) is unique."""

    __tablename__ = "exam_sections"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    exam_slug: Mapped[str] = mapped_column(String(60), ForeignKey("exams.slug", ondelete="CASCADE"), nullable=False, index=True)
    section_id: Mapped[str] = mapped_column(String(80), nullable=False)  # unique inside one exam
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    time_text: Mapped[str] = mapped_column(String(255), nullable=False)
    questions_text: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    marking: Mapped[Optional[str]] = mapped_column(Text)  # empty = answers are right or wrong
    example_title: Mapped[Optional[str]] = mapped_column(String(255))  # empty = no example
    example_answer: Mapped[Optional[str]] = mapped_column(Text)

    parts: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{part, what_happens, amount}]
    types: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{type, task}]
    criteria: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{name, meaning}]
    study: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{text}]
    practise: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{text}]
    rules: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{text}] ("Be careful")
    example_text: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))  # [{text}] paragraphs, our own text

    __table_args__ = (UniqueConstraint("exam_slug", "section_id", name="uq_exam_sections_exam_section"),)
