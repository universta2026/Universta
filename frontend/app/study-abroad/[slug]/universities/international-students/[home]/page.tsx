import CountryUniversitiesView, { countryUniversitiesMetadata } from "@/components/universities/CountryUniversitiesView";

type Props = { params: Promise<{ slug: string; home: string }> };

// /study-abroad/germany/universities/international-students/india : the universities that welcome students from India.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, home } = await params;
  return countryUniversitiesMetadata(slug, "home", home);
};
export default async function Page({ params }: Props) {
  const { slug, home } = await params;
  return <CountryUniversitiesView slug={slug} mode="home" home={home} />;
}
