// Country name -> ISO 2-letter code, for places that only have a country NAME (cost tables, destination cards).
// Where the countries table is available, use its country_code instead. Flag files: public/flags/svg/<code>.svg
const BY_NAME: Record<string, string> = {
  "united kingdom": "gb", uk: "gb", england: "gb", "united states": "us", usa: "us", "united states of america": "us",
  canada: "ca", australia: "au", "new zealand": "nz", ireland: "ie", germany: "de", france: "fr", netherlands: "nl",
  "the netherlands": "nl", italy: "it", spain: "es", portugal: "pt", sweden: "se", norway: "no", denmark: "dk",
  finland: "fi", switzerland: "ch", austria: "at", belgium: "be", poland: "pl", czechia: "cz", "czech republic": "cz",
  hungary: "hu", greece: "gr", turkey: "tr", russia: "ru", ukraine: "ua", japan: "jp", china: "cn", "south korea": "kr",
  korea: "kr", singapore: "sg", malaysia: "my", "hong kong": "hk", taiwan: "tw", thailand: "th", vietnam: "vn",
  indonesia: "id", philippines: "ph", india: "in", pakistan: "pk", bangladesh: "bd", "sri lanka": "lk", nepal: "np",
  "united arab emirates": "ae", uae: "ae", dubai: "ae", "saudi arabia": "sa", qatar: "qa", egypt: "eg", "south africa": "za",
  nigeria: "ng", kenya: "ke", ghana: "gh", brazil: "br", argentina: "ar", chile: "cl", mexico: "mx", colombia: "co",
  malta: "mt", cyprus: "cy", estonia: "ee", latvia: "lv", lithuania: "lt", luxembourg: "lu", iceland: "is", romania: "ro",
  bulgaria: "bg", croatia: "hr", serbia: "rs", georgia: "ge", kazakhstan: "kz", uzbekistan: "uz", israel: "il",
};

export function codeForName(name: string | null | undefined): string | null {
  return BY_NAME[(name ?? "").trim().toLowerCase()] ?? null;
}
