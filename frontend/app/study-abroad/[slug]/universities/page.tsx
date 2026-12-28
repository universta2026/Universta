import CountryUniversitiesView, { countryUniversitiesMetadata } from "@/components/universities/CountryUniversitiesView";

type Props = { params: Promise<{ slug: string }> };

// /study-abroad/germany/universities : the universities of the country, with the same search and filters as /universities.
export const generateMetadata = async ({ params }: Props) => countryUniversitiesMetadata((await params).slug, "list");
export default async function Page({ params }: Props) {
  return <CountryUniversitiesView slug={(await params).slug} mode="list" />;
}
