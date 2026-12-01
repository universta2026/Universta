import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Award, FileCheck, Globe, MessageCircle, Plane } from "lucide-react";
import HomeCountryPicker from "@/components/HomeCountryPicker";
import { CountryTile } from "@/components/PlaceTile";
import PopularCountries from "@/components/PopularCountries";
import SaveButton from "@/components/SaveButton";
import SectionBands, { type BandItem } from "@/components/SectionBands";
import SubNav from "@/components/SubNav";
import { DetailHero, Faq, LeadBand, NextStepsBand, Note, withHighlight } from "@/components/ui";
import { getCountries, getStudyAbroadContent, getStudyLevels, getSubjects, text } from "@/lib/api";
import { fill, internationalHref } from "@/lib/eligibility";
import SubjectIcon from "@/components/SubjectIcon";
import { focusName, resolveFocus, type Focus } from "@/components/StudyAbroadFromView";

// Also used with a `focus` for the subject-specific versions:
//   /study-abroad/<country>/<subject>[/<specialization>][/<level>]/international-students
// /study-abroad/<country>/international-students : "Study in <country> as an international student".
// The visitor picks their home country here (search box, popular countries, or by continent) and lands on
// /study-abroad/<country>/international-students/<home> (StudyAbroadFromView).
// Text is editable in page_content (page_key "study-abroad", section "intl"); the last argument of t() is the fallback.

async function load(slug: string, f?: Focus) {
  const countries = await getCountries();
  const country = countries.find((c) => c.slug === slug);
  if (!country) return null;
  if (!f) return { country, countries, focus: null };
  const focus = await resolveFocus(f);
  return focus ? { country, countries, focus } : null;
}

export async function studyAbroadInternationalMetadata(slug: string, f?: Focus): Promise<Metadata> {
  const d = await load(slug, f);
  if (!d) return { title: "Page not found | Universta" };
  if (d.focus) return { title: `Study ${focusName(d.focus)} in ${d.country.name} as an international student | Universta` };
  return { title: `Study in ${d.country.name} as an international student | Universta` };
}

export default async function StudyAbroadInternationalView({ slug, focus: f }: { slug: string; focus?: Focus }) {
  const d = await load(slug, f);
  if (!d) notFound();
  const { country, countries, focus } = d;
  const label = focus ? focusName(focus) : "";
  const subjectPath = focus ? [focus.subject.slug, focus.spec?.slug, focus.level?.slug].filter(Boolean).join("/") : "";
  const base = `/study-abroad/${country.slug}`;
  const [content, subjects, levels] = await Promise.all([
    getStudyAbroadContent(slug),
    getSubjects().catch(() => []),
    getStudyLevels(),
  ]);

  const v = { country: country.name, focus: label };
  const t = (key: string, fallback: string) => fill(text(content, "intl", key, fallback), v);
  const pairHref = (home: string) =>
    focus ? internationalHref({ subject: focus.subject.slug, spec: focus.spec?.slug, level: focus.level?.slug, from: home, destination: country.slug }) : `${base}/international-students/${home}`;

  const homes = countries.filter((c) => c.slug !== country.slug);
  const popular = homes.filter((c) => c.is_popular).map((c) => ({ name: c.name, slug: c.slug, code: c.country_code, href: pairHref(c.slug) }));
  const faq = [
    {
      q: t("q1", "Can international students study in {country}?"),
      a: t("a1", "Yes. {country} welcomes international students. What you need depends on your home country, so pick yours above to see the requirements."),
    },
    {
      q: t("q2", "Do the requirements change with my home country?"),
      a: t("a2", "They can. Visa rules, accepted qualifications, English-test exemptions and scholarships often depend on where you are from. Choose your country to see them for {country}."),
    },
    {
      q: t("q3", "Where can I check the latest rules?"),
      a: t("a3", "Always confirm on the official {country} government and university websites before you apply. Rules and fees change often."),
    },
  ];

  const items: BandItem[] = [
    {
      id: "overview",
      title: focus ? t("subject_overview_title", "Studying {focus} in {country} as an international student") : t("overview_title", "Studying in {country} as an international student"),
      children: (
        <>
          <div className="rich-panel">
            <p>
              {t(
                "overview_text",
                "Eligibility, exams, applications, the student visa, costs and scholarships for {country} can differ depending on where you come from. Tell us your home country and we will show exactly what you need.",
              )}
            </p>
          </div>
          <div className="mt-6">
            <Note>{t("overview_note", "Requirements change often. Always confirm the latest rules on the official {country} sites before you apply.")}</Note>
          </div>
        </>
      ),
    },
    {
      id: "home",
      title: t("pick_title", "Pick your home country"),
      intro: t("pick_intro", "Search for your country to see what you need to study in {country}."),
      children: (
        <>
          <HomeCountryPicker
            destination={country.slug}
            {...(focus ? { scoped: true, subject: focus.subject.slug, spec: focus.spec?.slug, level: focus.level?.slug } : {})}
            placeholder={t("pick_placeholder", "Search your home country")}
            focus={label || country.name}
            countries={homes.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))}
          />
          {/* Hidden until at least one country is flagged popular in the backend. */}
          {popular.length > 0 && (
            <div className="mt-8">
              <h3 className="t-h3 mb-4">{t("popular_title", "Popular countries")}</h3>
              <PopularCountries countries={popular} />
            </div>
          )}
        </>
      ),
    },
    { id: "faq", title: t("faq_title", "Studying in {country} as an international student"), children: <Faq items={faq} /> },
  ];

  const nav = [
    { id: "overview", label: t("nav_overview", "Overview") },
    { id: "home", label: t("nav_pick", "Pick your country") },
    { id: "faq", label: text(content, "nav", "faq", "FAQ") },
  ];

  return (
    <main>
      <DetailHero
        crumbs={[
          { label: text(content, "crumbs", "home", "Home"), href: "/" },
          { label: text(content, "crumbs", "study_abroad", "Study abroad"), href: "/study-abroad" },
          { label: country.name, href: base },
          ...(focus
            ? [
                { label: "Subjects", href: `${base}/subjects` },
                { label: focus.subject.name, href: `${base}/${focus.subject.slug}` },
                ...(focus.spec ? [{ label: focus.spec.name, href: `${base}/${focus.subject.slug}/${focus.spec.slug}` }] : []),
                ...(focus.level ? [{ label: focus.level.name, href: `${base}/${subjectPath}` }] : []),
              ]
            : []),
          { label: t("crumb", "International students") },
        ]}
        tile={focus ? <SubjectIcon name={focus.subject.icon_key} slug={focus.subject.slug} size="lg" /> : <CountryTile code={country.country_code} />}
        title={withHighlight(focus ? fill(text(content, "intl", "subject_title", "Study {focus} in {country} as an international student"), { focus: label, country: `{${country.name}}` }) : fill(text(content, "intl", "title", "Study in {country} as an international student"), { country: `{${country.name}}` }))}
        lead={focus ? t("subject_intro", "Tell us where you are from. We will show what you need to study {focus} in {country}: eligibility, exams, applications, the student visa, costs and scholarships.") : t("intro", "Tell us where you are from. We will show what you need to study in {country}: eligibility, exams, applications, the student visa, costs and scholarships.")}
        actions={
          <>
            <SaveButton item={{ kind: "country-intl", title: focus ? `${label} in ${country.name} as an international student` : `${country.name} as an international student`, country: { slug: country.slug, name: country.name, code: country.country_code } }} />
            <a className="btn btn-dark" href="#advice">
              {text(content, "hero", "cta", "Talk to an expert")}
            </a>
          </>
        }
        destination={country.name}
        facts={[
          { icon: Globe, label: t("home_label", "Home countries"), value: `${homes.length} countries` },
          {
            icon: Globe,
            label: t("destination_label", "Studying in"),
            value: (
              <Link className="fact-link" href={`/study-abroad/${country.slug}`}>
                {country.name}
              </Link>
            ),
          },
        ]}
      />
      <SubNav items={nav} />
      <SectionBands items={items} about={country.name} />

      <NextStepsBand
        title={text(content, "next_steps", "title", "Your next step")}
        items={[
          { icon: Award, title: "Scholarships", desc: `Funding for ${country.name}`, key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${country.name} (international students)`} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}
