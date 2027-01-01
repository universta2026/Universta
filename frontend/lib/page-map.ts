// The "page map" button (components/layout/PageMap.tsx): every page template of the website with a working example link.
// Change SAMPLE to try other data. Add a line here when a new page template is added under app/.
export const SAMPLE = {
  country: "australia",
  home: "india",
  university: "vit-victorian-institute-of-technology", // fully mapped to live data (598 courses)
  subject: "business-management",
  spec: "finance-business-management",
  level: "mba",
  course: "bachelor-of-business-vit-victorian-institute-of-technology", // a VIT course
};

const { country: c, home: h, university: u, subject: s, spec: sp, level: l, course: co } = SAMPLE;
const uni = `/universities/${u}`;
const cUni = `/study-abroad/${c}/universities/${u}`;

export type MapPage = { name: string; path: string };
export type MapGroup = { group: string; pages: MapPage[] };

export const PAGE_MAP: MapGroup[] = [
  {
    group: "Home",
    pages: [
      { name: "Home", path: "/" },
      { name: "International student: pick a field", path: "/international-student" },
    ],
  },
  {
    group: "Study abroad",
    pages: [
      { name: "Study abroad", path: "/study-abroad" },
      { name: "Country", path: `/study-abroad/${c}` },
      { name: "Country + Subjects", path: `/study-abroad/${c}/subjects` },
      { name: "Country + Subject", path: `/study-abroad/${c}/${s}` },
      { name: "Country + Subject + Specialization or Level", path: `/study-abroad/${c}/${s}/${sp}` },
      { name: "Country + Subject + Specialization + Level", path: `/study-abroad/${c}/${s}/${sp}/${l}` },
      { name: "Country + International students", path: `/study-abroad/${c}/international-students` },
      { name: "Country + Home country", path: `/study-abroad/${c}/international-students/${h}` },
      { name: "Country + Home country + Subjects", path: `/study-abroad/${c}/international-students/${h}/subjects` },
      { name: "Country + Subject + International students", path: `/study-abroad/${c}/${s}/international-students` },
      { name: "Country + Subject + Home country", path: `/study-abroad/${c}/${s}/international-students/${h}` },
      { name: "Country + Specialization or Level + International students", path: `/study-abroad/${c}/${s}/${sp}/international-students` },
      { name: "Country + Specialization or Level + Home country", path: `/study-abroad/${c}/${s}/${sp}/international-students/${h}` },
      { name: "Country + Specialization + Level + International students", path: `/study-abroad/${c}/${s}/${sp}/${l}/international-students` },
      { name: "Country + Specialization + Level + Home country", path: `/study-abroad/${c}/${s}/${sp}/${l}/international-students/${h}` },
    ],
  },
  {
    group: "Courses",
    pages: [
      { name: "Courses", path: "/courses" },
      { name: "Courses of one university", path: `/courses?university=VIT` },
      { name: "Course (the old /courses/<id> address moves to the one below)", path: `${uni}/courses/${l}/${co}` },
    ],
  },
  {
    group: "Subjects",
    pages: [
      { name: "Subjects", path: "/subjects" },
      { name: "Subject", path: `/subjects/${s}` },
      { name: "Subject + Specialization or Level", path: `/subjects/${s}/${sp}` },
      { name: "Subject + Specialization + Level", path: `/subjects/${s}/${sp}/${l}` },
      { name: "Subject + International student", path: `/subjects/${s}/international-student` },
      { name: "Subject + Home country", path: `/subjects/${s}/international-student/${h}` },
      { name: "Subject + International students", path: `/subjects/${s}/international-students` },
      { name: "Subject + International students + Home country", path: `/subjects/${s}/international-students/${h}` },
      { name: "Specialization or Level + International student", path: `/subjects/${s}/${sp}/international-student` },
      { name: "Specialization or Level + Home country", path: `/subjects/${s}/${sp}/international-student/${h}` },
      { name: "Specialization + Level + International student", path: `/subjects/${s}/${sp}/${l}/international-student` },
      { name: "Specialization + Level + Home country", path: `/subjects/${s}/${sp}/${l}/international-student/${h}` },
      { name: "Specialization", path: `/specializations/${sp}` },
      { name: "Specialization + Level", path: `/specializations/${sp}/${l}` },
    ],
  },
  {
    group: "Universities",
    pages: [
      { name: "Universities", path: "/universities" },
      { name: "University", path: uni },
      { name: "University + Courses", path: `${uni}/courses` },
      { name: "University + Courses + Study level", path: `${uni}/courses/${l}` },
      { name: "University + Subjects", path: `${uni}/subjects` },
      { name: "University + Subject", path: `${uni}/${s}` },
      { name: "University + Subject + Level", path: `${uni}/${s}/${l}` },
      { name: "University + Specialization", path: `${uni}/${s}/${sp}` },
      { name: "University + Specialization + Level", path: `${uni}/${s}/${sp}/${l}` },
      { name: "University + Subjects + International students", path: `${uni}/subjects/international-students` },
      { name: "University + Subjects + Home country", path: `${uni}/subjects/international-students/${h}` },
      { name: "University + Subject + International students", path: `${uni}/${s}/international-students` },
      { name: "University + Subject + Home country", path: `${uni}/${s}/international-students/${h}` },
      { name: "University + Specialization or Level + International students", path: `${uni}/${s}/${sp}/international-students` },
      { name: "University + Specialization or Level + Home country", path: `${uni}/${s}/${sp}/international-students/${h}` },
      { name: "University + Specialization + Level + International students", path: `${uni}/${s}/${sp}/${l}/international-students` },
      { name: "University + Specialization + Level + Home country", path: `${uni}/${s}/${sp}/${l}/international-students/${h}` },
    ],
  },
  {
    group: "Country + Universities",
    pages: [
      { name: "Country + Universities", path: `/study-abroad/${c}/universities` },
      { name: "Country + Universities + International students", path: `/study-abroad/${c}/universities/international-students` },
      { name: "Country + Universities + Home country", path: `/study-abroad/${c}/universities/international-students/${h}` },
      { name: "Country + University + Subjects + International students", path: `${cUni}/subjects/international-students` },
      { name: "Country + University + Subjects + Home country", path: `${cUni}/subjects/international-students/${h}` },
      { name: "Country + University + Subject + International students", path: `${cUni}/${s}/international-students` },
      { name: "Country + University + Subject + Home country", path: `${cUni}/${s}/international-students/${h}` },
      { name: "Country + University + Courses", path: `${cUni}/courses` },
      { name: "Country + University + Courses + Study level", path: `${cUni}/courses/${l}` },
      { name: "Country + University + Courses + Study level + Course", path: `${cUni}/courses/${l}/${co}` },
      { name: "Country + University + Specialization or Level", path: `${cUni}/${s}/${sp}` },
      { name: "Country + University + Specialization or Level + International students", path: `${cUni}/${s}/${sp}/international-students` },
      { name: "Country + University + Specialization or Level + Home country", path: `${cUni}/${s}/${sp}/international-students/${h}` },
      { name: "Country + University + Specialization + Level", path: `${cUni}/${s}/${sp}/${l}` },
      { name: "Country + University + Specialization + Level + International students", path: `${cUni}/${s}/${sp}/${l}/international-students` },
      { name: "Country + University + Specialization + Level + Home country", path: `${cUni}/${s}/${sp}/${l}/international-students/${h}` },
    ],
  },
  {
    group: "Scholarships",
    pages: [
      { name: "Scholarships", path: "/scholarships" },
      { name: "Scholarships + Country", path: `/scholarships/${c}` },
      { name: "Scholarships + Country + Home country", path: `/scholarships/${c}/${h}` },
      { name: "Scholarships + Study level", path: "/scholarships/undergraduate" },
      { name: "Scholarships + Home country", path: `/scholarships/international-students/${h}` },
      { name: "Scholarships + Funding type", path: "/scholarships/fully-funded" },
      { name: "Scholarships + Funding type + Home country", path: `/scholarships/fully-funded/${h}` },
      { name: "Scholarships + Provider type", path: "/scholarships/government" },
      { name: "Scholarships + Provider type + Home country", path: `/scholarships/government/${h}` },
      { name: "Scholarship", path: "/scholarships/chevening" },
    ],
  },
  {
    group: "Exams",
    pages: [
      { name: "Exams", path: "/exams" },
      { name: "Exams + Country", path: "/exams?country=germany" },
      { name: "Exam", path: "/exams/ielts" },
    ],
  },
  {
    group: "Student visa",
    pages: [
      { name: "Student visa: pick a destination", path: "/visa" },
      { name: "Student visa + Country", path: `/visa/${c}` },
      { name: "Student visa + Country + Home country", path: `/visa/${c}/${h}` },
    ],
  },
];
