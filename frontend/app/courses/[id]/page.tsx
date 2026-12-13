import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { Calendar, Clock, GraduationCap, Landmark } from "lucide-react";
import { CountryTile } from "@/components/PlaceTile";
import { Band, DetailHero, InfoTable, LeadBand, Note, Section, withHighlight } from "@/components/ui";
import { getCourse } from "@/lib/api";
import { withUtm } from "@/lib/utm";

type Props = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const c = await getCourse((await params).id);
  if (!c) return { title: "Course not found | Universta" };
  return {
    title: `${c.name} at ${c.university_name} | Universta`,
    description: `${c.name} (${c.study_level}) at ${c.university_name}, ${[c.city, c.country_name].filter(Boolean).join(", ")}. Duration, intakes, fees and official course page.`,
    alternates: { canonical: `/courses/${c.id}` },
  };
}

const link = (url: string | null, label = "Official page") =>
  url ? (
    <a href={withUtm(url)} target="_blank" rel="noopener noreferrer">
      {label}
    </a>
  ) : null;

// /courses/<id> : one course of one university. Only fields that have a value are shown; fees are printed exactly as the
// university publishes them (never converted or averaged).
export default async function CoursePage({ params }: Props) {
  const c = await getCourse((await params).id);
  if (!c) notFound();

  const real = (rows: [string, React.ReactNode][]) => rows.filter(([, v]) => v);
  const place = [c.city, c.country_name].filter(Boolean).join(", ");
  const flag = c.country_code.length === 2 ? c.country_code : null;
  const intake = c.intake.length ? c.intake.join(", ") : c.start_dates;

  const details = real([
    ["Course", c.name],
    ["English name", c.name_en && c.name_en !== c.name ? c.name_en : null],
    ["Study level", c.study_level],
    ["University", <Link key="u" href={`/universities/${c.university_slug}`}>{c.university_name}</Link>],
    ["Location", place],
    ["Duration", c.duration],
    ["Study mode", c.study_mode],
    ["Language of instruction", c.language_of_instruction],
    ["Intake", intake],
    ["Credits", c.credits],
    ["Application deadline", c.application_deadline],
  ]);

  const fees = real([
    ["Course fee", c.course_fee_text],
    ["Who it applies to", c.course_fee_text ? c.course_fee_audience : null],
    ["Source", c.course_fee_text ? link(c.course_fee_source_url, "Course fee page") : null],
    [`Fees at ${c.study_level} level (university)`, c.university_fee_text],
    ["Who it applies to ", c.university_fee_text ? c.university_fee_audience : null],
    ["How this was found", c.university_fee_text ? c.university_fee_basis : null],
    ["Source ", c.university_fee_text ? link(c.university_fee_source_url, "University fee page") : null],
  ]);

  return (
    <main>
      <DetailHero
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Courses", href: "/courses" },
          { label: c.name },
        ]}
        tile={<CountryTile code={flag} />}
        title={withHighlight(`{${c.name.replace(/[{}]/g, "")}}`)}
        lead={`${c.university_name} - ${place}`}
        destination={c.country_slug ? c.country_name : undefined}
        facts={[
          { icon: GraduationCap, label: "Study level", value: c.study_level || "-" },
          { icon: Clock, label: "Duration", value: c.duration ?? "-" },
          { icon: Calendar, label: "Intake", value: intake ?? "-" },
          { icon: Landmark, label: "University", value: c.university_name },
        ]}
      />

      <div className="bands">
        <Band>
          <Section id="details" title="Course details">
            {c.needs_verification && <Note>This course was collected automatically and is still being verified. Check the official course page before you apply.</Note>}
            <div className="mt-6">
              <InfoTable rows={details} />
            </div>
            <p className="mt-4">
              {c.course_url && <a className="btn btn-outline btn-sm" href={withUtm(c.course_url)} target="_blank" rel="noopener noreferrer">View on the university website</a>}
            </p>
          </Section>
        </Band>

        {c.entry_requirements && (
          <Band>
            <Section id="entry" title="Entry requirements">
              <p>{c.entry_requirements}</p>
            </Section>
          </Band>
        )}

        {c.specializations.length > 0 && (
          <Band>
            <Section id="specializations" title="Specializations">
              <ul className="ticks">
                {c.specializations.map((s) => (
                  <li key={s.slug}>
                    {s.subject_name}: {s.name}
                  </li>
                ))}
              </ul>
            </Section>
          </Band>
        )}

        {fees.length > 0 && (
          <Band>
            <Section id="fees" title="Fees" intro="Exactly as published by the university. Check the source for the current amount.">
              <InfoTable rows={fees} />
            </Section>
          </Band>
        )}
      </div>

      <LeadBand about={c.name} />
    </main>
  );
}
