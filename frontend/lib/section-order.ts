// Site rule for the pages of a university, subject, specialization or level: when the page has a courses section it comes second,
// right after the overview. Apply it to the sections and to the tabs of the same page so both stay in step; a list without a
// "courses" entry is returned as it is.
export function coursesSecond<T extends { id: string }>(list: T[]): T[] {
  const i = list.findIndex((x) => x.id === "courses");
  if (i < 2) return list;
  return [...list.slice(0, 1), list[i], ...list.slice(1, i), ...list.slice(i + 1)];
}
