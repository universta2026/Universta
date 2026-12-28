import CountryUniversitiesView, { countryUniversitiesMetadata } from "@/components/universities/CountryUniversitiesView";

type Props = { params: Promise<{ slug: string }> };

// /study-abroad/germany/universities/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => countryUniversitiesMetadata((await params).slug, "pick");
export default async function Page({ params }: Props) {
  return <CountryUniversitiesView slug={(await params).slug} mode="pick" />;
}
