"""The one definition of a scholarship row. The workbook, CSV, JSON Schema, SQL and data dictionary are all generated from COLUMNS."""
from datetime import date
from typing import Any

PROVIDER_TYPES = ["University", "Government", "NGO", "Foundation", "Corporate", "International Organisation", "Research Institution", "Other"]
FUNDING_TYPES = ["Fully Funded", "Partially Funded", "Tuition Waiver", "Stipend", "Grant", "Fellowship", "Bursary", "Other"]
LEVELS = ["High School", "Undergraduate", "Diploma", "Postgraduate", "Masters", "PhD", "Postdoctoral", "Research", "Other"]
APPLICATION_STATUSES = ["Open", "Upcoming", "Closed", "Rolling", "Not Announced", "Discontinued", "Unknown"]
VERIFICATION = ["Verified", "Partially Verified", "Unverified", "Discontinued"]
CATEGORIES = ["University", "Government", "Organisation", "International Programme"]
DEADLINE_TYPES = ["Fixed", "Annual", "Rolling", "Varies", "Not Announced"]
CONFIDENCE = ["High", "Medium", "Low"]
RENEWABLE = ["Yes", "No", "Conditional"]
GENDER = ["Any", "Women", "Men"]
RESEARCH = ["Completed", "In Progress", "Not Started"]
CURRENCIES = {"USD", "EUR", "GBP", "AUD", "CAD", "NZD", "CHF", "SEK", "JPY", "KRW", "CNY", "INR", "HKD", "TRY", "ARS", "XCD", "ALL", "AOA", "AMD", "DZD", "AFN", "HUF", "SAR", "SGD", "AWG", "BSD", "BHD", "BDT", "BBD", "BYN", "AZN",
              "ZAR", "NOK", "DKK", "PLN", "CZK", "THB", "MYR", "IDR", "TWD", "AED", "QAR", "RUB", "BRL", "MXN", "NGN", "KES", "GHS", "EGP", "PKR", "LKR", "NPR", "BTN", "BWP", "BND", "BOB", "BAM", "BZD", "BMD", "XOF", "XAF"}

# name, type (str | list | int | number | date), allowed values, required, meaning
COLUMNS: list[tuple[str, str, list | None, bool, str]] = [
    ("scholarship_id", "str", None, True, "Permanent ID (SCH-000001). Never reused or changed."),
    ("scholarship_name", "str", None, True, "Official name. An English name is used when the funder gives one, otherwise the original."),
    ("scholarship_slug", "str", None, True, "Unique, URL-safe name."),
    ("provider_name", "str", None, True, "Who awards it. Matches providers.provider_name."),
    ("provider_type", "str", PROVIDER_TYPES, True, "Kind of provider."),
    ("scholarship_category", "str", CATEGORIES, True, "Where it belongs in the research: university, government, organisation or international programme."),
    ("funding_type", "str", FUNDING_TYPES, False, "Main kind of funding. Empty = not published yet."),
    ("host_country", "list", None, False, "Countries where the award is offered or run. Names as in COUNTRIES. Empty when it is worldwide."),
    ("eligible_countries", "list", None, False, 'Countries whose people can apply. ["ALL"] = no country limit (exceptions are in other_eligibility_conditions). Empty = not stated.'),
    ("eligible_nationalities", "list", None, False, "Filled only when the rule is about citizenship, otherwise empty."),
    ("study_destination", "list", None, False, 'Countries where you can study with it. ["ALL"] = no fixed destination.'),
    ("eligible_universities", "list", None, False, "Universities you must attend, if limited."),
    ("eligible_courses", "list", None, False, "Named courses, if limited."),
    ("eligible_fields_of_study", "list", None, False, "Subject areas, if limited."),
    ("education_level", "list", LEVELS, False, "Level(s) of study it pays for."),
    ("degree_type", "list", None, False, "Degree names given by the funder."),
    ("minimum_academic_requirements", "str", None, False, "Academic rule in words."),
    ("minimum_gpa", "number", None, False, "Number only, on the scale named in minimum_academic_requirements."),
    ("language_requirements", "str", None, False, "Language rule in words."),
    ("age_limit", "int", None, False, "Highest age allowed. Different limits per level are in other_eligibility_conditions."),
    ("gender_eligibility", "str", GENDER, False, "Empty = the funder states no rule."),
    ("financial_need_requirement", "str", None, False, "Need or income rule in words."),
    ("other_eligibility_conditions", "str", None, False, "All other rules."),
    ("benefits_description", "str", None, False, "What you receive."),
    ("tuition_coverage_percentage", "number", None, False, "Highest share of tuition covered, 0 to 100."),
    ("tuition_coverage_amount", "number", None, False, "Highest tuition amount, in `currency`."),
    ("living_allowance", "str", None, False, "Living support in words."),
    ("monthly_stipend", "number", None, False, "Amount per month, in `currency`. The lowest rate when there are several."),
    ("travel_allowance", "str", None, False, "Travel support in words."),
    ("accommodation_benefits", "str", None, False, "Housing support in words."),
    ("health_insurance", "str", None, False, "Insurance in words."),
    ("other_financial_benefits", "str", None, False, "Other money or support."),
    ("total_funding_value", "number", None, False, "Highest total value of one award, in `currency`, when the funder states it."),
    ("currency", "str", None, False, "ISO 4217 code for all amounts in the row."),
    ("application_start_date", "date", None, False, "ISO 8601. The round named in academic_year."),
    ("application_deadline", "date", None, False, "ISO 8601. The round named in academic_year. Never estimated."),
    ("deadline_type", "str", DEADLINE_TYPES, False, "Annual = same window each year, exact next date not published."),
    ("application_status", "str", APPLICATION_STATUSES, True, "On the day of the export (worked out from the dates when there are any)."),
    ("application_url", "str", None, False, "Where you apply."),
    ("official_source_url", "str", None, True, "The funder's or government's own page with the facts."),
    ("additional_source_urls", "list", None, False, "Other pages used."),
    ("application_process", "str", None, False, "How you apply."),
    ("required_documents", "list", None, False, "Documents asked for."),
    ("selection_criteria", "str", None, False, "How winners are chosen."),
    ("scholarship_duration", "str", None, False, "How long the funding lasts."),
    ("renewable", "str", RENEWABLE, False, "Conditional = you must re-apply or meet conditions."),
    ("number_of_awards", "int", None, False, "Awards per round, when stated."),
    ("academic_year", "str", None, False, "The round the facts describe."),
    ("last_verified_date", "date", None, True, "Day the official page was read."),
    ("verification_status", "str", VERIFICATION, True, "See README, section Verification."),
    ("data_confidence", "str", CONFIDENCE, True, "High, Medium or Low."),
    ("information_notes", "str", None, False, "Doubts, conflicts and limits. Show to editors, not to visitors."),
    ("created_at", "date", None, True, "Day the row was first saved."),
    ("updated_at", "date", None, True, "Day a value last changed."),
]
NAMES = [c[0] for c in COLUMNS]
TYPE = {c[0]: c[1] for c in COLUMNS}
ALLOWED = {c[0]: c[2] for c in COLUMNS if c[2]}
REQUIRED = [c[0] for c in COLUMNS if c[3]]
COUNTRY_LISTS = ("host_country", "eligible_countries", "study_destination")


def type_errors(row: dict[str, Any]) -> list[tuple[str, str]]:
    """Wrong types, values outside the allowed lists, unknown columns."""
    bad = [(k, "unknown column") for k in row if k not in TYPE]
    for name, kind, allowed, _, _ in COLUMNS:
        v = row.get(name)
        if v in (None, "", []):
            continue
        if kind == "list":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                bad.append((name, "must be a list of texts"))
                continue
        elif kind in ("int", "number"):
            if isinstance(v, bool) or not isinstance(v, int if kind == "int" else (int, float)) or v < 0:
                bad.append((name, f"must be a positive number, got {v!r}"))
        elif not isinstance(v, str):
            bad.append((name, "must be text"))
        elif kind == "date":
            try:
                if date.fromisoformat(v).isoformat() != v:
                    raise ValueError
            except ValueError:
                bad.append((name, f"not an ISO date: {v!r}"))
        if allowed:
            bad += [(name, f"value not allowed: {x!r}") for x in (v if isinstance(v, list) else [v]) if x not in allowed]
    if row.get("currency") and row["currency"] not in CURRENCIES:
        bad.append(("currency", f"unknown code {row['currency']!r}"))
    if (row.get("tuition_coverage_percentage") or 0) > 100:
        bad.append(("tuition_coverage_percentage", "above 100"))
    if row.get("application_start_date") and row.get("application_deadline") and row["application_start_date"] > row["application_deadline"]:
        bad.append(("application_deadline", "before the start date"))
    return bad
