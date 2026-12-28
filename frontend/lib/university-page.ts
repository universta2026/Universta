import { getCountries, getSubjects, getUniversity, type Subject, type UniversitySubjectCourses } from "@/lib/api";
import { resolveFocus, type Focus } from "@/components/study-abroad/StudyAbroadFromView";

// Shared by every /universities/<slug>/... and /study-abroad/<country>/universities/<slug>/... page.
// `country` (a slug) is the study-abroad version of the page: the university must be in that country.
// `home` is the student's home country (the international-students pages); it must differ from the university's country.
// `focus` is the subject [/ specialization] [/ level] the page is about; the university must offer the subject.
export async function loadUniversityPage(slug: string, opts: { country?: string; home?: string; focus?: Focus } = {}) {
  const u = await getUniversity(slug);
  if (!u) return null;
  const [countries, offered] = await Promise.all([getCountries(), getSubjects(undefined, u.slug).catch(() => [])]);
  const dest = countries.find((c) => c.slug === u.country_slug);
  if (opts.country && dest?.slug !== opts.country) return null;
  const home = opts.home ? countries.find((c) => c.slug === opts.home) : undefined;
  if (opts.home && (!home || !dest || home.slug === dest.slug)) return null;
  let focus = null;
  if (opts.focus) {
    if (!offered.some((s) => s.slug === opts.focus!.subject)) return null;
    focus = await resolveFocus(opts.focus, { allLevels: true });
    if (!focus) return null;
  }
  return { u, dest, countries, home, focus, offered };
}

type Loaded = NonNullable<Awaited<ReturnType<typeof loadUniversityPage>>>;

// Where the pages of one university live: /universities/<slug> or, from a country, /study-abroad/<country>/universities/<slug>.
export const uniBase = (uniSlug: string, country?: string) => (country ? `/study-abroad/${country}/universities/${uniSlug}` : `/universities/${uniSlug}`);

// The path of a subject [/ specialization] [/ level] under a university base.
export const focusPath = (f: Loaded["focus"]) => (f ? [f.subject.slug, f.spec?.slug, f.level?.slug].filter(Boolean).join("/") : "subjects");

// Breadcrumbs down to the focus. Pages that only exist for a university (the university, its subjects and the plain subject page)
// always link to their /universities/... address; the deeper pages stay inside the country when the page is the study-abroad version.
export function universityCrumbs(d: Pick<Loaded, "u" | "dest" | "focus">, scoped: boolean) {
  const { u, dest, focus } = d;
  const plain = `/universities/${u.slug}`;
  const deep = uniBase(u.slug, scoped ? dest?.slug : undefined);
  return [
    { label: "Home", href: "/" },
    ...(scoped && dest
      ? [{ label: "Study abroad", href: "/study-abroad" }, { label: dest.name, href: `/study-abroad/${dest.slug}` }, { label: "Universities", href: `/study-abroad/${dest.slug}/universities` }]
      : [{ label: "Universities", href: "/universities" }]),
    { label: u.name, href: plain },
    { label: "Subjects", href: `${plain}/subjects` },
    ...(focus
      ? [
          { label: focus.subject.name, href: `${plain}/${focus.subject.slug}` },
          ...(focus.spec ? [{ label: focus.spec.name, href: `${deep}/${focus.subject.slug}/${focus.spec.slug}` }] : []),
          ...(focus.level ? [{ label: focus.level.name, href: `${deep}/${focusPath(focus)}` }] : []),
        ]
      : []),
  ];
}

// A university's subject cards list only the specializations it has courses in. `matched` is GET /universities/<slug>/courses
// (its `subjects[].specializations` = slug -> course count). A subject the API sent no counts for keeps all its specializations.
export function onlyOfferedSpecializations(subjects: Subject[], matched: UniversitySubjectCourses[]): Subject[] {
  const counts = new Map(matched.filter((m) => m.specializations).map((m) => [m.subject.slug, m.specializations!]));
  return subjects.map((s) => {
    const c = counts.get(s.slug);
    return c ? { ...s, specializations: s.specializations.filter((sp) => (c[sp.slug] ?? 0) > 0) } : s;
  });
}
