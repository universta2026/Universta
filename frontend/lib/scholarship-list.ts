import { SCHOLARSHIP_DETAILS } from "./scholarship-details";
import { EU, type Base, type Scholarship } from "./scholarships";

// The scholarships. Every fact was read on the funder's own pages (`sources`) on SCHOLARSHIPS_CHECKED. What we could not confirm there is
// left out (the pages then point to the official website) or explained in `note`.
// TEMPORARY: it lives here until the backend serves it. Pages only use getScholarships / getScholarship, so only those change then.

const UK = "United Kingdom", US = "United States", IN = "India";

// The same country has several names in the sources; these follow the countries table.
const GREAT = ["Bangladesh", "China", "Egypt", "Germany", "Ghana", "Greece", IN, "Indonesia", "Italy", "Kenya", "Malaysia", "Mexico", "Nigeria", "Pakistan", "Spain", "Thailand", "Turkey", US, "Vietnam"];
const COMMONWEALTH = [
  "Bangladesh", "Belize", "Botswana", "Dominica", "Eswatini", "Fiji", "Gabon", "Gambia", "Ghana", "Grenada", "Guyana", IN, "Jamaica", "Kenya", "Kiribati", "Lesotho", "Malawi", "Malaysia", "Maldives", "Mauritius",
  "Montserrat", "Mozambique", "Namibia", "Nauru", "Nigeria", "Pakistan", "Papua New Guinea", "Rwanda", "Saint Helena", "Saint Lucia", "Saint Vincent and the Grenadines", "Samoa", "Sierra Leone", "Solomon Islands",
  "South Africa", "Sri Lanka", "Tanzania", "Togo", "Tonga", "Tuvalu", "Uganda", "Vanuatu", "Zambia",
];
const SWEDISH_INSTITUTE = [
  "Armenia", "Azerbaijan", "Bangladesh", "Belarus", "Bolivia", "Brazil", "Colombia", "Ecuador", "Egypt", "Ethiopia", "Georgia", "Guatemala", "Indonesia", "Iraq", "Jordan", "Kenya", "Liberia", "Malaysia", "Mexico",
  "Moldova", "Morocco", "Nigeria", "Peru", "Philippines", "Rwanda", "Senegal", "South Africa", "Tanzania", "Thailand", "Uganda", "Ukraine", "Uzbekistan", "Vietnam", "Zambia",
];
const RHODES = [
  "American Samoa", "Anguilla", "Antigua and Barbuda", "Australia", "Bahamas", "Barbados", "Belize", "Benin", "Bermuda", "Botswana", "British Virgin Islands", "Burkina Faso", "Burundi", "Cabo Verde",
  "Canada", "Cayman Islands", "China", "Côte d’Ivoire", "Dominica", "Eswatini", "Gambia", "Germany", "Ghana", "Grenada", "Guam", "Guinea", "Guinea-Bissau", "Guyana", "Hong Kong", "India", "Israel",
  "Jamaica", "Jordan", "Kenya", "Lebanon", "Lesotho", "Liberia", "Malawi", "Malaysia", "Mali", "Mauritania", "Montserrat", "Namibia", "New Zealand", "Niger", "Nigeria", "Northern Mariana Islands",
  "Pakistan", "Palestine", "Puerto Rico", "Rwanda", "Saint Helena", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Saudi Arabia", "Senegal", "Sierra Leone", "Singapore",
  "South Africa", "South Sudan", "Syria", "São Tomé and Príncipe", "Tanzania", "Togo", "Trinidad and Tobago", "Turks and Caicos Islands", "US Virgin Islands", "Uganda", "United Arab Emirates",
  "United States", "Zambia", "Zimbabwe",
];
const AUSTRALIA_AWARDS = [
  "Algeria", "Angola", "Bangladesh", "Bhutan", "Botswana", "Brunei", "Cambodia", "Côte d’Ivoire", "Democratic Republic of the Congo", "Egypt", "Ethiopia", "Fiji", "French Polynesia", "Gambia",
  "Ghana", "Guinea", "Indonesia", "Kenya", "Kiribati", "Laos", "Madagascar", "Malawi", "Malaysia", "Maldives", "Marshall Islands", "Mauritius", "Micronesia", "Mongolia", "Morocco", "Mozambique",
  "Myanmar", "Namibia", "Nauru", "Nepal", "New Caledonia", "Nigeria", "Niue", "Pakistan", "Palau", "Papua New Guinea", "Philippines", "Rwanda", "Samoa", "Sierra Leone", "Singapore", "Solomon Islands",
  "South Africa", "Sri Lanka", "Tanzania", "Thailand", "Timor-Leste", "Tonga", "Tuvalu", "Uganda", "Vanuatu", "Vietnam", "Wallis and Futuna", "Zambia", "Zimbabwe",
];
const MANAAKI = [
  "Cambodia", "Fiji", "French Polynesia", "Indonesia", "Kiribati", "Laos", "Malaysia", "Marshall Islands", "Micronesia", "Nauru", "Nepal", "New Caledonia", "Niue", "Palau", "Papua New Guinea",
  "Philippines", "Samoa", "Solomon Islands", "Thailand", "Timor-Leste", "Tonga", "Tuvalu", "Vanuatu", "Vietnam", "Wallis and Futuna",
];
// "Sending partners" for full degrees in the 2027/28 call.
const HUNGARY = [
  "Albania", "Algeria", "Angola", "Argentina", "Armenia", "Azerbaijan", "Bahrain", "Bangladesh", "Belarus", "Belize", "Bolivia", "Bosnia and Herzegovina", "Botswana", "Brazil", "Brunei",
  "Burkina Faso", "Burundi", "Cabo Verde", "Cambodia", "Chad", "Chile", "China", "Colombia", "Costa Rica", "Cuba", "Democratic Republic of the Congo", "Dominican Republic", "Ecuador", "Egypt",
  "El Salvador", "Equatorial Guinea", "Eritrea", "Ethiopia", "Gambia", "Georgia", "Guinea-Bissau", "Honduras", "India", "Indonesia", "Iran", "Iraq", "Israel", "Japan", "Jordan", "Kazakhstan", "Kenya",
  "Kosovo", "Kyrgyzstan", "Laos", "Lebanon", "Liberia", "Libya", "Madagascar", "Malaysia", "Maldives", "Marshall Islands", "Mauritius", "Mexico", "Moldova", "Mongolia", "Montenegro", "Morocco",
  "Mozambique", "Nigeria", "North Macedonia", "Oman", "Pakistan", "Palestine", "Panama", "Paraguay", "Peru", "Philippines", "Russia", "Rwanda", "Saint Lucia", "Serbia", "Seychelles", "Sierra Leone",
  "Singapore", "South Korea", "Sri Lanka", "Sudan", "Syria", "Taiwan", "Tajikistan", "Tanzania", "Thailand", "Turkey", "Turkmenistan", "Uganda", "Ukraine", "United Arab Emirates", "Uruguay",
  "Uzbekistan", "Venezuela", "Vietnam", "Yemen",
];

const ALL: Base[] = [
  {
    slug: "chevening", name: "Chevening Scholarships", by: "UK Foreign, Commonwealth and Development Office and partners", type: "Government",
    where: [UK], levels: ["Master's"], funding: "full", amount: "Fully funded one-year master's", confirmed: [IN],
    about: "The UK government's international scholarship for future leaders. It pays for a one-year master's degree at a UK university.",
    who: [
      "You are a citizen of a Chevening-eligible country or territory",
      "You have at least two years (2,800 hours) of work experience after your bachelor's degree",
      "Your bachelor's degree qualifies you for a UK master's, and you finished it at least two years before the deadline",
      "You will return to your home country for at least two years afterwards",
    ],
    steps: [
      { title: "Choose three courses", text: "Apply to three different eligible master's courses in the UK." },
      { title: "Apply online", text: "Use the application system from your country's page on the Chevening website." },
      { title: "Go to the interview", text: "Shortlisted applicants are interviewed in March and April." },
      { title: "Send your offer", text: "You need an unconditional offer from one of your courses by 8 July 2027." },
    ],
    dates: "Opened in August 2026 and closed in October 2026 for study in 2027-28. Results come from mid-June 2027.", closes: "2026-10-06",
    sources: ["https://www.chevening.org/scholarships/", "https://www.chevening.org/resource-hub/guidance/eligibility/", "https://www.chevening.org/application-timeline", "https://www.chevening.org/scholarship/india/"],
  },
  {
    slug: "commonwealth-masters", name: "Commonwealth Master's Scholarships", by: "Commonwealth Scholarship Commission in the UK", type: "Government",
    where: [UK], levels: ["Master's"], funding: "full", amount: "Full tuition, £1,712 a month (£2,000 in London) and flights", open: COMMONWEALTH,
    about: "For students from eligible low and middle income Commonwealth countries who could not afford to study in the UK without it.",
    who: [
      "You are a citizen of an eligible Commonwealth country (or have refugee status there) and live in one permanently",
      "By September 2027 you hold an upper second-class (2:1) degree, or a lower second-class degree plus a relevant postgraduate qualification",
      "You could not afford to study in the UK without this scholarship",
      "You will return home after the scholarship",
    ],
    steps: [
      { title: "Find your nominator", text: "Apply through your national nominating agency or an approved organisation. Each can set its own rules and an earlier closing date." },
      { title: "Fill in the CSC form", text: "You must also apply on the Commission's own system, CSC Central." },
      { title: "Wait for the result", text: "Nominators send their candidates by December, and you hear the outcome by July." },
    ],
    dates: "Closed on 20 October 2026 for study starting in September or October 2027.", closes: "2026-10-20",
    sources: ["https://cscuk.fcdo.gov.uk/scholarships/commonwealth-masters-scholarships/"],
  },
  {
    slug: "great-scholarships", name: "GREAT Scholarships", by: "British Council, the GREAT Britain campaign and UK universities", type: "Government",
    where: [UK], levels: ["Master's"], funding: "partial", amount: "At least £10,000 towards tuition", open: GREAT,
    about: "Money towards the tuition fee of a one-year taught postgraduate course. For 2027-28 there are over 150 scholarships at over 75 UK universities.",
    notCovered: ["The rest of the tuition fee", "Living costs"],
    who: ["You are from one of the 19 countries on the list", "You apply for a one-year taught postgraduate course that is part of the scheme", "You meet the university's own conditions"],
    steps: [
      { title: "Open your country's page", text: "The British Council lists the universities and courses for each country." },
      { title: "Apply for the course", text: "Apply to the university for one of the listed courses." },
      { title: "Apply for the scholarship", text: "Follow that university's instructions. Each one runs its own application." },
    ],
    dates: "Each university sets its own deadline.",
    sources: ["https://study-uk.britishcouncil.org/scholarships-funding/great-scholarships"],
  },
  {
    slug: "gates-cambridge", name: "Gates Cambridge Scholarships", by: "Gates Cambridge Trust, University of Cambridge", type: "University",
    where: [UK], levels: ["Master's", "PhD"], funding: "full", amount: "Full cost of studying at Cambridge, with £23,152 a year to live on", open: "any",
    about: "Around 70 full-cost scholarships a year for a postgraduate degree in any subject at the University of Cambridge. About two thirds go to PhD students.",
    notCovered: ["Bench fees and scientific equipment", "Costs of a partner"],
    who: ["You are a citizen of any country outside the UK", "You apply for a PhD, an MLitt or a full-time one-year postgraduate course at Cambridge", "Some courses do not count, such as the MBA, MFin, PGCE, MASt and clinical medicine"],
    steps: [
      { title: "Choose your course", text: "Find it in Cambridge's course directory and note its funding deadline." },
      { title: "Apply once", text: "Fill in the funding section of the Cambridge application, and send all documents and references by the deadline." },
      { title: "Wait for the shortlist", text: "All applicants hear the outcome by 8 March 2027. Shortlisted ones go on to the selection panels." },
    ],
    dates: "Usually 8 December 2026 or 6 January 2027, depending on your course. US citizens living in the USA had an earlier round that closed on 14 October 2026.", opens: "2026-09-11", closes: "2027-01-06",
    sources: ["https://www.gatescambridge.org/programme/the-scholarship/", "https://www.gatescambridge.org/apply/eligibility/", "https://www.gatescambridge.org/apply/timeline/"],
  },
  {
    slug: "rhodes", name: "Rhodes Scholarship", by: "Rhodes Trust, University of Oxford", type: "Foundation",
    where: [UK], levels: ["Master's", "PhD"], funding: "full", amount: "Oxford fees, a yearly living stipend and flights", open: RHODES,
    about: "A postgraduate scholarship for outstanding young people from around the world to study at the University of Oxford.",
    who: ["You meet the citizenship and residency rules of the Rhodes region you apply through", "You are within its age limit: usually 18 to 24, and up to 27 in special cases", "You have finished a bachelor's degree with grades that meet your Oxford course's entry requirements"],
    steps: [
      { title: "Find your region", text: "Rules and dates differ by country, so read the page of your own Rhodes region (for example India)." },
      { title: "Apply to Rhodes", text: "Rounds open around June and close between August and October." },
      { title: "Go to the interview", text: "Interviews take place between October and December." },
      { title: "Apply to Oxford", text: "Selected scholars then apply for their course." },
    ],
    dates: "The last round is closed. Applications reopen in 2027 for study from 2028.",
    note: "The costs covered and the usual months come from the Rhodes Trust's student presentation for an earlier round.",
    sources: ["https://www.rhodeshouse.ox.ac.uk/scholarships/the-rhodes-scholarship/", "https://www.rhodeshouse.ox.ac.uk/scholarships/applications/india/", "https://www.rhodeshouse.ox.ac.uk/media/p4pl3mzi/rhodes-scholarship-presentation-students.pdf", "https://www.rhodeshouse.ox.ac.uk/scholarships/constituency-information/"],
  },
  {
    slug: "clarendon-fund", name: "Clarendon Fund Scholarships", by: "University of Oxford", type: "University",
    where: [UK], levels: ["Master's", "PhD"], funding: "full", amount: "Full Oxford course fees and a living grant", open: "any",
    about: "Over 200 new scholarships a year for postgraduate study at Oxford, in any subject. There is no separate form: applying for your course on time is enough.",
    who: ["You apply for a new master's or DPhil (PhD) course at Oxford, full-time or part-time", "Any nationality and any subject", "You have an excellent record: most scholars hold a first-class degree or equal", "You do not hold a deferred offer"],
    steps: [
      { title: "Check your course's deadline", text: "It is in December or January. The course page shows which one." },
      { title: "Apply for the course", text: "You are considered for Clarendon automatically." },
      { title: "Wait for an email", text: "Most offers go out by the end of April. If you hear nothing by mid-June, you were not selected." },
    ],
    dates: "The December or January deadline of your Oxford course.",
    sources: ["https://www.ox.ac.uk/admissions/graduate/fees-and-funding/funding/clarendon", "https://www.ox.ac.uk/admissions/graduate/fees-and-funding/funding/clarendon/applicants"],
  },
  {
    slug: "fulbright-nehru-masters", name: "Fulbright-Nehru Master's Fellowships", by: "United States-India Educational Foundation (USIEF)", type: "Government",
    where: [US], levels: ["Master's"], funding: "full", amount: "Tuition, living costs and flights for up to two years", open: [IN],
    about: "For Indian professionals with leadership experience who want to do a master's degree in the USA and return to contribute to their communities.",
    notCovered: ["Costs of family members", "Any part above USIEF's budget, which you may need to pay yourself"],
    who: [
      "You are an Indian citizen",
      "You have a four-year bachelor's degree, or a master's or full-time postgraduate diploma if your bachelor's was shorter, with at least 55% marks",
      "You have at least three years of full-time paid work experience in your field",
      "You do not hold, and are not studying for, another US degree",
      "Central and state government employees cannot apply",
    ],
    steps: [
      { title: "Check the fields", text: "Only the fields named in the year's call are accepted, for example economics, public health or urban planning." },
      { title: "Apply online", text: "Fill in the form with USIEF's instructions and checklist. Employed applicants add their employer's endorsement." },
      { title: "Go to the interview", text: "USIEF interviews the shortlist, and nominees then take tests such as the TOEFL and GRE." },
    ],
    dates: "The call usually opens in February. USIEF publishes the closing date each year.",
    note: "The benefits and rules here are from the 2026-27 call. Read the newest call before you apply.",
    sources: ["https://www.usief.org.in/fellowships/fulbright-nehru-masters-fellowships/", "https://usief.org.in/fulbright-fellowships/fellowships-for-indian-citizen/faqs-fellowships-for-indian-citizens/"],
  },
  {
    slug: "knight-hennessy", name: "Knight-Hennessy Scholars", by: "Stanford University", type: "University",
    where: [US], levels: ["Master's", "PhD"], funding: "full", amount: "Stanford tuition, a living stipend and one trip a year", open: "any", except: ["Iran"],
    about: "Funding for up to three years of any full-time graduate degree at Stanford, with a leadership program. There are no quotas by subject or country.",
    notCovered: ["Taxes on the stipend", "Years after the third: longer degrees use the department's own funding"],
    who: ["You are applying to a full-time Stanford graduate degree, such as an MA, MS, MBA, JD, MD or PhD", "You earned your first bachelor's degree in January 2020 or later (for the 2027 group)", "No limits on age, home university or field"],
    steps: [
      { title: "Apply to Knight-Hennessy", text: "This is its own application, with its own deadline." },
      { title: "Apply to your Stanford program", text: "Send a separate application to the department. Both must accept you." },
    ],
    dates: "Applications for the 2027 group are closed. Applications for the 2028 group open in June 2027.",
    sources: ["https://knight-hennessy.stanford.edu/admission", "https://knight-hennessy.stanford.edu/admission/eligibility", "https://knight-hennessy.stanford.edu/program/funding"],
  },
  {
    slug: "erasmus-mundus", name: "Erasmus Mundus Joint Masters", by: "European Union (Erasmus+)", type: "Government",
    where: [], whereLabel: "Several European countries", eu: true, levels: ["Master's"], funding: "full", amount: "Participation costs, travel, visa and a living allowance", open: "any",
    about: "Master's degrees run together by universities in at least three countries. You study in more than one of them, and the best-ranked applicants get a full scholarship.",
    who: ["Students from all over the world can apply", "You have a bachelor's degree, or are in your last year and graduate before the master's starts", "You meet the entry requirements of the program you choose"],
    steps: [
      { title: "Search the catalogue", text: "The EU's course catalogue lists all current programs." },
      { title: "Apply to the program", text: "You apply directly to the universities that run it, not to the EU." },
      { title: "Ask for the scholarship", text: "Each program's website explains how to apply with a scholarship." },
    ],
    dates: "Most programs take applications between October and January for the next academic year. Each sets its own date.",
    sources: ["https://erasmus-plus.ec.europa.eu/opportunities/opportunities-for-individuals/students/erasmus-mundus-joint-masters"],
  },
  {
    slug: "france-excellence-eiffel-scholarship", name: "France Excellence Eiffel Scholarship", by: "French Ministry for Europe and Foreign Affairs", type: "Government",
    where: ["France"], levels: ["Master's", "PhD"], funding: "partial", amount: "€1,200 a month (master's) or €2,000 (PhD)", open: "any",
    about: "Helps French universities attract top foreign students. It gives money to live on and pays for travel, but not the tuition fee.",
    notCovered: ["Tuition fees"],
    who: ["You are a foreign student, up to 29 years old for a master's or up to 35 for a PhD", "Your subject is in one of the program's fields, for example science and technology, economics and management, or French language and history", "A French institution agrees to put you forward"],
    steps: [
      { title: "Contact the French university", text: "Ask the international office if it proposes students for Eiffel, and its internal deadline." },
      { title: "Send it your documents", text: "Only the institution can apply. Applications sent by students are not accepted." },
      { title: "Wait for the results", text: "Campus France publishes them from 12 April 2027." },
    ],
    dates: "Institutions must send applications by 6 January 2027. The university's own deadline for you is earlier.", closes: "2027-01-06",
    sources: ["https://www.campusfrance.org/en/eiffel-scholarship-program-of-excellence", "https://www.campusfrance.org/en/france-excellence-eiffel-scholarship-implementation"],
  },
  {
    slug: "eth-excellence", name: "ETH Excellence Scholarship (ESOP)", by: "ETH Zurich", type: "University",
    where: ["Switzerland"], levels: ["Master's"], funding: "full", amount: "CHF 13,500 a semester and no tuition fee", open: "any",
    about: "About 60 scholarships a year for excellent students who start a master's degree at ETH Zurich, with mentoring and a network.",
    who: ["You are in the top 10% of your bachelor's program", "You are not already in a master's program and do not hold a master's degree", "You apply for a master's at ETH Zurich (not a MAS)"],
    steps: [
      { title: "Apply for the master's", text: "The scholarship is part of the same online application (eApply)." },
      { title: "Write a pre-proposal", text: "Add your own idea for a master's thesis, following ETH's guidelines." },
      { title: "Name your referees", text: "Two professors may need to send a reference letter." },
    ],
    dates: "Open from 1 to 30 November 2026 for a start in autumn 2027. Decisions come by the end of March.", opens: "2026-11-01", closes: "2026-11-30",
    sources: ["https://ethz.ch/students/en/studies/financial/scholarships/excellencescholarship.html"],
  },
  {
    slug: "swiss-government-excellence", name: "Swiss Government Excellence Scholarships", by: "Swiss Confederation (SERI)", type: "Government",
    where: ["Switzerland"], levels: ["Master's", "PhD"], funding: "partial", amount: "CHF 2,450 a month",
    about: "For young researchers who already have a master's degree and want to do a PhD or research in Switzerland. A few countries also have a scholarship for a first master's in the arts.",
    who: ["You are not older than 35", "For a PhD or research stay: you have a master's degree and a supervisor in Switzerland (open to 183 countries)", "For the arts: you have a bachelor's degree and admission, or proof that you applied (26 countries only)"],
    steps: [
      { title: "Check your country", text: "The website shows which scholarships your country can get, and the deadline." },
      { title: "Find a supervisor", text: "A professor in Switzerland must agree to guide your research." },
      { title: "Apply through the Swiss embassy", text: "Swiss diplomatic missions receive the applications. Applying is free." },
    ],
    dates: "The round for 2027-28 opened on 20 August 2026, with a different deadline for each country. The next one starts in August 2027.",
    note: "The Swiss government warns about fake scholarship offers in its name. It never asks you to send money.",
    sources: ["https://www.sbfi.admin.ch/en/swiss-government-excellence-scholarships"],
  },
  {
    slug: "stipendium-hungaricum", name: "Stipendium Hungaricum", by: "Hungarian government", type: "Government",
    where: ["Hungary"], levels: ["Bachelor's", "Master's", "PhD"], funding: "full", amount: "Free tuition, a monthly stipend and help with housing", open: HUNGARY,
    about: "The Hungarian government's scholarship for full degrees at universities in Hungary, open to partner countries.",
    who: ["Your country has an agreement with Hungary", "Your country's sending partner nominates you", "You meet the entry requirements of your chosen course"],
    steps: [
      { title: "Check your sending partner", text: "This is the office in your home country that nominates students. It can have its own form and deadline." },
      { title: "Apply online", text: "Use the Stipendium Hungaricum application system and choose your courses." },
      { title: "Pass the selection", text: "The university checks your level before the final decision." },
    ],
    dates: "Open for 2027-28. The deadline was extended to 1 February 2027, 2 pm Hungarian time.", closes: "2027-02-01",
    note: "The deadline is from the official application website. The official pages with the benefits did not load when we checked, so those come from other websites. The stipend is small, so expect to add money of your own for living costs.",
    sources: ["https://apply.stipendiumhungaricum.hu/", "https://stipendiumhungaricum.hu/", "https://www.elte.hu/en/dstore/document/364793/BA_MA_OTM_Call_for_Applications_2027_28.pdf"],
  },
  {
    slug: "swedish-institute-global-professionals", name: "SI Scholarship for Global Professionals", by: "Swedish Institute", type: "Government",
    where: ["Sweden"], levels: ["Master's"], funding: "full", amount: "Full tuition, SEK 12,000 a month and a travel grant", open: SWEDISH_INSTITUTE,
    about: "For professionals from 34 countries who want a one- or two-year master's degree in Sweden and plan to drive change at home.",
    notCovered: ["Insurance", "Costs of family members", "The University Admissions application fee"],
    who: ["You are a citizen of one of the 34 listed countries (India is not on the list for 2027-28)", "You have work experience and leadership experience", "You apply for an eligible master's in governance, public health, entrepreneurship and innovation, or STEM", "You have to pay tuition fees in Sweden"],
    steps: [
      { title: "Apply for the master's", text: "Apply through University Admissions by 15 January 2027 and pay its application fee on time." },
      { title: "Apply for the scholarship", text: "The SI portal is open from 8 to 24 February 2027. Use SI's own templates." },
      { title: "Get the results", text: "Admission results come on 1 April 2027 and scholarship results on 22 April 2027." },
    ],
    dates: "Open from 8 to 24 February 2027. Apply for the master's first, by 15 January 2027.", opens: "2027-02-08", closes: "2027-02-24",
    sources: ["https://si.se/en/apply/scholarships/swedish-institute-scholarships-for-global-professionals/"],
  },
  {
    slug: "nl-scholarship", name: "NL Scholarship", by: "Dutch Ministry of Education and Dutch universities", type: "Government",
    where: ["Netherlands"], levels: ["Bachelor's", "Master's"], funding: "partial", amount: "€5,000 in the first year", open: "any", except: [...EU, "Iceland", "Liechtenstein", "Norway"],
    about: "A one-time amount for students from outside the European Economic Area who start a bachelor's or master's in the Netherlands.",
    notCovered: ["The rest of the tuition fee", "Later years"],
    who: ["Your nationality is from outside the EEA", "You apply for a full-time bachelor's or master's at a participating institution", "You do not already have a degree from the Netherlands", "You meet the institution's own requirements"],
    steps: [
      { title: "Pick a participating institution", text: "The list changes every year. The official page has the current one." },
      { title: "Apply for the course", text: "Follow the institution's normal application." },
      { title: "Apply for the scholarship", text: "Use the institution's own form and deadline." },
    ],
    dates: "The round for 2027-28 is open. Each institution sets its own deadline.",
    sources: ["https://www.studyinnl.org/finances/nl-scholarship"],
  },
  {
    slug: "government-of-ireland", name: "Government of Ireland International Education Scholarship", by: "Higher Education Authority, Ireland", type: "Government",
    where: ["Ireland"], levels: ["Master's", "PhD"], amount: "To be published with the 2027 call",
    about: "A very competitive scholarship for international students who want to do a master's, postgraduate diploma or PhD in Ireland.",
    who: ["You are an international student", "You want to study at level 9 or 10 in Ireland: a master's, postgraduate diploma or PhD"],
    steps: [
      { title: "Watch the official page", text: "The 2027 call will be published there, with the amount, rules and dates." },
      { title: "Apply for your course", text: "Start your course application in Ireland early, so you are ready when the call opens." },
    ],
    dates: "The 2027 call was not published yet when we checked.",
    sources: ["https://hea.ie/policy/internationalisation/goi-ies/"],
  },
  {
    slug: "australia-awards", name: "Australia Awards Scholarships", by: "Australian Department of Foreign Affairs and Trade", type: "Government",
    where: ["Australia"], levels: ["Bachelor's", "Master's", "PhD"], funding: "full", amount: "Full tuition, living costs, flights and health cover", open: AUSTRALIA_AWARDS,
    about: "For people from developing partner countries, mainly in the Indo-Pacific, to study full-time in Australia and use their skills back home.",
    notCovered: ["Health cover for family members"],
    who: ["You are a citizen of a participating country", "You study full-time at a participating Australian institution", "You leave Australia for at least two years after the scholarship, or you must pay the money back"],
    steps: [
      { title: "Find your country's page", text: "It shows the study levels, fields and dates for your country." },
      { title: "Choose a course", text: "Pick one at a participating university or TAFE institution." },
      { title: "Apply", text: "Follow the instructions for your country." },
    ],
    dates: "Opening and closing dates differ by country. See the official list.",
    sources: ["https://www.dfat.gov.au/people-to-people/australia-awards/australia-awards-scholarships", "https://www.dfat.gov.au/people-to-people/australia-awards/participating-countries"],
  },
  {
    slug: "research-training-program", name: "Research Training Program (RTP)", by: "Australian Government, through universities", type: "Government",
    where: ["Australia"], levels: ["Master's", "PhD"], amount: "Fee offset, a stipend (A$35,550 base rate in 2027), or both", open: "any",
    about: "Government money that Australian universities give to students doing a research master's or a PhD, including students from abroad.",
    who: ["You do a research master's or a research doctorate at an eligible Australian university", "You meet the university's own selection rules"],
    steps: [
      { title: "Find a supervisor", text: "Research places usually start with a supervisor and a topic." },
      { title: "Ask the university", text: "Each one has its own application and dates. You can apply at more than one." },
    ],
    dates: "Each university sets its own rounds.",
    sources: ["https://www.education.gov.au/research-block-grants/research-training-program"],
  },
  {
    slug: "manaaki-new-zealand", name: "Manaaki New Zealand Scholarships", by: "New Zealand Government", type: "Government",
    where: ["New Zealand"], levels: ["Bachelor's", "Master's", "PhD"], funding: "full", amount: "Full scholarship for a degree in New Zealand", open: MANAAKI,
    about: "Full scholarships for citizens of eligible developing countries to study full-time in New Zealand, or in some cases in the Pacific.",
    who: ["You are a citizen of an eligible country and have lived there for the last two years", "You are at least 18. Applicants under 40 are preferred", "You have the work experience the scheme asks for", "You will contribute to your country for at least two years afterwards"],
    steps: [
      { title: "Check your country and subject", text: "Only some countries and subjects are accepted. The website has an eligibility questionnaire." },
      { title: "Research your course", text: "PhD applicants should contact possible supervisors early." },
      { title: "Apply online", text: "Shortlisted applicants take an English test later in the process." },
    ],
    dates: "Open from 1 to 31 March 2027.", opens: "2027-03-01", closes: "2027-03-31",
    sources: ["https://www.nzscholarships.govt.nz/international-tertiary-students/", "https://www.nzscholarships.govt.nz/check-eligibility-criteria", "https://www.nzscholarships.govt.nz/types-of-manaaki-scholarships/", "https://www.nzscholarships.govt.nz/check-eligible-countries/"],
  },
  {
    slug: "lester-b-pearson", name: "Lester B. Pearson International Scholarship", by: "University of Toronto", type: "University",
    where: ["Canada"], levels: ["Bachelor's"], funding: "full", amount: "Tuition, books, fees and residence for four years", open: "any",
    about: "The University of Toronto's top award for international students starting a bachelor's degree. About 37 students get it each year.",
    who: ["You need a study permit for Canada", "You are in your last year of school, or finished no earlier than June 2026", "Your school nominates you. Each school can nominate one student", "You start at the University of Toronto in September 2027, and are not already in higher education"],
    steps: [
      { title: "Ask your school", text: "Your counsellor or principal must nominate you. New schools can apply to join." },
      { title: "Apply to the university", text: "Apply to at least one bachelor's program at the University of Toronto." },
      { title: "Send the scholarship form", text: "You get a private link after your school has nominated you." },
    ],
    dates: "For September 2027: school nomination by 9 October, university application by 16 October and scholarship form by 6 November 2026.", closes: "2026-10-09",
    note: "The university does not work with agents for this scholarship. Only your school can nominate you.",
    sources: ["https://future.utoronto.ca/pearson/about/"],
  },
  {
    slug: "ubc-international-scholars", name: "UBC International Scholars Program", by: "University of British Columbia", type: "University",
    where: ["Canada"], levels: ["Bachelor's"], amount: "Set by your financial need", open: "any",
    about: "For international students with excellent grades and leadership who cannot study at UBC without real financial help. One application covers several awards.",
    who: ["You will study in Canada on a study permit", "You come directly from secondary school and finished no earlier than June 2026", "It is your first bachelor's degree", "You have top grades and can prove significant financial need"],
    steps: [
      { title: "Choose a program", text: "Some degrees are not eligible, such as nursing and dual degrees." },
      { title: "Get nominated", text: "Your school fills in a nomination and a teacher recommends you." },
      { title: "Apply to UBC", text: "You need a UBC student number for the award application." },
      { title: "Send the award application", text: "Add your essays and your family's financial documents." },
    ],
    dates: "Closed on 2 December 2026 for September 2027. Results come between February and April.", closes: "2026-12-02",
    sources: ["https://you.ubc.ca/financial-planning/scholarships-awards-international-students/international-scholars/"],
  },
  {
    slug: "mext", name: "MEXT Scholarship", by: "Japanese Government", type: "Government",
    where: ["Japan"], levels: ["Bachelor's", "Master's", "PhD"], funding: "full", amount: "No tuition, a monthly allowance and flights", open: "any", except: ["North Korea", "Taiwan"],
    about: "The Japanese government's scholarship for foreign students. There are seven types, from vocational college to research degrees.",
    who: ["Bachelor's: you are under 25 and have finished 12 years of school", "Master's and PhD (research students): you are under 35 and can be admitted to a Japanese graduate school", "The types on offer differ by country"],
    steps: [
      { title: "Choose your route", text: "Apply through the Japanese embassy in your country, or be recommended by a Japanese university." },
      { title: "Prepare for the tests", text: "The embassy route has written tests: Japanese and English for research students, plus maths (and science for science courses) for a bachelor's." },
      { title: "Go to the interview", text: "The embassy runs the first selection in your country." },
    ],
    dates: "Set by the Japanese embassy in your country, or by the university.",
    sources: ["https://www.studyinjapan.go.jp/en/planning/scholarships/mext-scholarships/", "https://www.studyinjapan.go.jp/en/_mt/2026/04/01-2027_Research_Guidelines_E.pdf"],
  },
  {
    slug: "global-korea-scholarship", name: "Global Korea Scholarship (GKS)", by: "Korean Government (NIIED)", type: "Government",
    where: ["South Korea"], levels: ["Bachelor's", "Master's", "PhD"], funding: "full", amount: "Tuition, a monthly allowance, flights and a year of Korean", open: "any",
    about: "The Korean government's scholarship. Bachelor's students first take a year of Korean lessons, then start their degree. The 2027 bachelor's and associate round has 286 places.",
    who: ["Bachelor's: you are under 25", "You have a grade average of at least 80%, or the equal on another scale", "You and your parents are not Korean citizens", "Most places are for listed countries. One science and engineering program is open to all"],
    steps: [
      { title: "Choose one route", text: "Apply through the Korean embassy in your country, or directly to a Korean university." },
      { title: "Prepare certified documents", text: "Transcripts, certificates, a recommendation letter and a study plan." },
      { title: "Pass three rounds", text: "The embassy or university, then NIIED, then the universities select." },
    ],
    dates: "For bachelor's degrees in 2027, the embassy route closed on 30 September 2026 and universities closed by November. Master's and PhD students have their own round and guidelines.",
    note: "The amounts and age limit here are from the 2027 guidelines for bachelor's and associate degrees.",
    sources: ["https://www.studyinkorea.go.kr/"],
  },
  {
    slug: "chinese-government-scholarship", name: "Chinese Government Scholarship (CSC)", by: "China Scholarship Council", type: "Government",
    where: ["China"], levels: ["Bachelor's", "Master's", "PhD"], funding: "full", amount: "Tuition, housing and CNY 2,500 to 3,500 a month", open: "any",
    about: "Funding from the Chinese government to study at designated universities in China, at every level.",
    who: ["You are not a Chinese citizen and are in good health", "You are under 25 for a bachelor's, under 35 for a master's or under 40 for a PhD", "For a bachelor's you need a CSCA test score", "For a master's or PhD taught in Chinese you need HSK level 4"],
    steps: [
      { title: "Choose a program", text: "Bilateral places go through an office in your home country. University places go through the Chinese university." },
      { title: "Contact the university", text: "Ask for its admission documents." },
      { title: "Apply online", text: "Use the Study in China website with the agency number of your embassy or university." },
    ],
    dates: "Differs by country and university. As an example, the round for US citizens closes on 15 February 2027.",
    sources: ["https://www.campuschina.org/content/details3_74776.html", "https://us.china-embassy.gov.cn/eng/lxfw/studyinchina/chinesegovernmentscholarship/"],
  },
  {
    slug: "hong-kong-phd-fellowship", name: "Hong Kong PhD Fellowship Scheme", by: "Research Grants Council, Hong Kong", type: "Government",
    where: ["Hong Kong"], levels: ["PhD"], funding: "partial", amount: "HK$344,400 a year and a travel allowance", open: "any",
    about: "400 fellowships a year for new PhD students at eight universities in Hong Kong, whatever their country or work experience.",
    who: ["You want to start a full-time PhD at one of the eight universities", "Any nationality", "You show strong grades, research ability, communication and leadership"],
    steps: [
      { title: "Make the first application", text: "Apply in the scheme's online system to get a reference number." },
      { title: "Apply to the universities", text: "Send your PhD applications with that number before each university's deadline." },
    ],
    dates: "Closed on 1 December 2026 for the 2027-28 academic year.", closes: "2026-12-01",
    note: "The scheme's page does not mention tuition fees. The University of Hong Kong says it waives them for its fellows. Ask the other universities.",
    sources: ["https://cerg1.ugc.edu.hk/hkpfs/index.html", "https://cerg1.ugc.edu.hk/hkpfs/apply.html"],
  },
  {
    slug: "turkiye-scholarships", name: "Türkiye Scholarships (Türkiye Bursları)", by: "Turkish Government", type: "Government",
    where: ["Turkey"], levels: ["Bachelor's", "Master's", "PhD"], funding: "full", amount: "Tuition, housing, a stipend and flights", open: "any",
    about: "A Turkish government scholarship that also places you at a university. Everything from the language year to the flight home is included.",
    who: ["Citizens of all countries except Turkey", "You are under 21 for a bachelor's, under 30 for a master's or under 35 for a PhD", "You have at least 70% for a bachelor's, 75% for a master's or PhD, or 90% for medicine, dentistry and pharmacy"],
    steps: [
      { title: "Search for programs", text: "Use the program search on the official website." },
      { title: "Apply online", text: "Use the TBBS application system. The website lists the documents." },
    ],
    dates: "Every year from 10 January to 20 February.", opens: "2027-01-10", closes: "2027-02-20",
    note: "The dates are the ones the official website gives for every year. It had not announced the 2027 round separately when we checked.",
    sources: ["https://www.turkiyeburslari.gov.tr/fulltimeprograms", "https://www.turkiyeburslari.gov.tr/scholarshipsprograms"],
  },
  {
    slug: "kaust-fellowship", name: "KAUST Fellowship", by: "King Abdullah University of Science and Technology", type: "University",
    where: ["Saudi Arabia"], levels: ["Master's", "PhD"], funding: "full", amount: "Full tuition, housing and US$20,000 to 30,000 a year", open: "any",
    about: "Funding for master's and PhD students at KAUST, a graduate university for science and technology on the Red Sea.",
    who: ["You have a place on a KAUST master's or PhD program", "Students with other sponsors may not be eligible"],
    steps: [
      { title: "Apply to KAUST", text: "Apply for a master's or PhD through its admissions website." },
      { title: "Read your offer", text: "The details of the fellowship come with the offer of a place." },
    ],
    dates: "Check the admission dates on the official website.",
    sources: ["https://admissions.kaust.edu.sa/fees-funding", "https://www.kaust.edu.sa/study/applying-to-kaust"],
  },
  {
    slug: "inlaks", name: "Inlaks Scholarship", by: "Inlaks Shivdasani Foundation", type: "Foundation",
    where: [UK, US], whereLabel: "UK, USA and Europe", eu: true, levels: ["Master's", "PhD"], funding: "full", amount: "Up to US$120,000", open: [IN],
    about: "For young Indian graduates of exceptional talent to study at a top university in the UK, the USA or Europe.",
    who: ["You hold an Indian passport and live in India", "You were born on or after 1 January 1996 (2026 rule)", "You have at least 65% in arts, law and social sciences, or 70% in science and maths", "You already have an offer from the university", "Not for business, computer science, medicine, tourism and most engineering courses"],
    steps: [
      { title: "Get your offer first", text: "Applications without proof of admission are not considered." },
      { title: "Apply online", text: "Use the form on the foundation's website when the round is open. Art students add a portfolio." },
      { title: "Go to two interviews", text: "The first is online, the final one is in Mumbai." },
    ],
    dates: "The 2026 round is closed. Check the website for the 2027 dates.",
    note: "The rules here are from the 2026 round, so the birth date and other limits can change.",
    sources: ["https://www.inlaksfoundation.org/scholarships/"],
  },
  {
    slug: "jn-tata-endowment", name: "J N Tata Endowment Loan Scholarship", by: "J N Tata Endowment", type: "Foundation",
    where: [], whereLabel: "Any country abroad", levels: ["Master's", "PhD"], funding: "loan", amount: "Up to ₹20 lakh, at 2% interest", open: [IN],
    about: "A loan scholarship for Indian students, given on merit since 1892. You can use it for a master's, PhD or postdoctoral study abroad, in any subject.",
    who: ["You are an Indian citizen, not older than 45", "You have a degree from a recognised Indian university with at least 60% on average", "You are going for full-time postgraduate study, not a bachelor's, exchange or online course", "You have a guarantor. No collateral is needed"],
    steps: [
      { title: "Apply online", text: "You can apply before you have an offer from a university." },
      { title: "Take the aptitude test", text: "Shortlisted applicants take an online test, in April last time." },
      { title: "Go to the interview", text: "Subject experts interview applicants in May and June. Results come in July." },
    ],
    dates: "The last round opened on 5 January 2026 and closed in March. Check the website for the 2027 dates.",
    sources: ["https://jntataendowment.org/", "https://jntataendowment.org/eligibility-criteria/", "https://jntataendowment.org/faqs/"],
  },
];

const LIST: Scholarship[] = ALL.map((s) => ({ ...s, ...SCHOLARSHIP_DETAILS[s.slug] }));

export const getScholarships = () => LIST;
export const getScholarship = (slug: string) => LIST.find((s) => s.slug === slug);
