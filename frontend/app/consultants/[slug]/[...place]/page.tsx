import type { Metadata } from "next";
import ConsultantPlacePage, { placeMetadata, type Query } from "@/components/consultants/ConsultantPlacePage";

type Props = { params: Promise<{ slug: string; place: string[] }>; searchParams: Query };
const pathOf = async (params: Props["params"]) => {
  const { slug, place } = await params;
  return [slug, ...place].join("/");
};

// /consultants/<state>/<city or area> and /consultants/<state>/<city>/<area>.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return placeMetadata(await pathOf(params));
}

export default async function Page({ params, searchParams }: Props) {
  return <ConsultantPlacePage path={await pathOf(params)} query={searchParams} />;
}
