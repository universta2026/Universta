// Full student guides, by exam slug (only IELTS so far). ExamView shows these in place of the short facts of lib/exam-details.ts.
// Every list is flat rows of the same shape, so each one becomes one database table / one Excel sheet, keyed by exam slug.
// Facts: read on 27 December 2026 from ielts.org and the pages in `sources`. `study`, `practise` and `example` are written by us.
export type GuideSection = {
  id: string;
  name: string;
  time: string;
  questions: string;
  summary: string;
  parts: { part: string; what: string; amount: string }[];
  types: { type: string; task: string }[]; // question types, or what a task can ask
  criteria: { name: string; meaning: string }[]; // how an examiner marks it (empty = marked right or wrong)
  rules: string[]; // what costs you marks
  study: string[];
  practise: string[];
  example: { title: string; text: string[]; answer: string };
};

export type ExamGuide = {
  intro: string[];
  need: { situation: string; answer: string }[];
  versions: { name: string; who: string; differs: string }[];
  sections: GuideSection[];
  schedule: { order: string; section: string; time: string; work: string }[];
  scheduleNote: string;
  ways: { name: string; where: string; writing: string; speaking: string; results: string }[];
  waysNote: string;
  testDay: string[];
  fees: { country: string; local: string; usd: string }[];
  feesNote: string;
  extraFees: { what: string; when: string; india: string }[];
  scoreSteps: { title: string; text: string }[];
  marks: { band: string; listening: string; reading: string }[];
  overall: { listening: string; reading: string; writing: string; speaking: string; average: string; band: string }[];
  bands: { band: string; level: string; meaning: string }[];
  targets: { where: string; overall: string; each: string; source: string }[];
  after: { title: string; text: string }[];
  steps: { title: string; text: string }[];
  links: { label: string; url: string }[];
  faq: { q: string; a: string }[];
  sources: string[];
};

const EXAMINER = [
  { name: "Vocabulary (lexical resource)", meaning: "How wide your range of words is, and how correctly you use them." },
  { name: "Grammar (range and accuracy)", meaning: "Whether you use different sentence types, and how few mistakes you make." },
];

export const EXAM_GUIDES: Record<string, ExamGuide> = {
  ielts: {
    intro: [
      "IELTS is an English test. It shows a university how well you can listen, read, write and speak in English. If English is not your first language, most universities that teach in English will ask for a test like this before they accept you.",
      "You cannot pass or fail IELTS. You get a score from 0 to 9, called a band. Your university decides which band you need. For example, it may ask for 6.5 overall, with at least 6.0 in every section.",
      "There is no textbook to memorise. IELTS tests what you can do in English, so you prepare by improving your English and by learning how the test works. This page explains both.",
    ],
    need: [
      { situation: "You want to do a bachelor's, master's or PhD taught in English", answer: "Yes, take IELTS Academic. This is the test on this page." },
      { situation: "You are a doctor or nurse who needs professional registration", answer: "Usually IELTS Academic. Check with the organisation that registers you." },
      { situation: "You are moving for work or migration, not for a degree", answer: "Usually IELTS General Training, which is a different test." },
      { situation: "You studied in English before", answer: "Maybe not. Some universities accept that instead, so ask before you pay for a test." },
    ],
    versions: [
      { name: "IELTS Academic", who: "University study and professional registration", differs: "Academic reading texts. In Writing you describe a graph or diagram and write an essay." },
      { name: "IELTS General Training", who: "Work, training and migration", differs: "Reading and Writing are different. Listening and Speaking are the same." },
      { name: "IELTS for UKVI", who: "UK visas that need an approved, secure test", differs: "The same test and scores, taken in person at an approved centre with extra security." },
    ],
    sections: [
      {
        id: "listening", name: "Listening", time: "About 30 minutes", questions: "40 questions in 4 parts",
        summary: "You listen to four recordings and answer questions while you listen. Each recording is played only once. You hear different accents, including British, Australian, New Zealand and North American.",
        parts: [
          { part: "Part 1", what: "Two people talking about an everyday topic, such as travel plans", amount: "10 questions" },
          { part: "Part 2", what: "One person speaking about an everyday topic, such as local facilities", amount: "10 questions" },
          { part: "Part 3", what: "Two main speakers discussing study, such as students with a tutor", amount: "10 questions" },
          { part: "Part 4", what: "One person speaking on an academic subject, like a lecture", amount: "10 questions" },
        ],
        types: [
          { type: "Multiple choice", task: "Choose one answer from three, or several from a longer list." },
          { type: "Matching", task: "Match a list of items from the recording to a list of options." },
          { type: "Plan, map or diagram", task: "Label a map, a building plan or a picture of equipment." },
          { type: "Form, notes, table or flow chart", task: "Fill the gaps with words you hear, or from a list." },
          { type: "Sentence completion", task: "Finish sentences that sum up the recording." },
          { type: "Short answers", task: "Answer a question in a few words, such as a place, price or time." },
        ],
        criteria: [],
        rules: ["Writing more words than the limit loses the mark. \"No more than two words\" means one or two.", "The answers come in the same order as the recording. If you miss one, move on to the next."],
        study: ["Numbers, dates, prices, times and spelled-out names", "Words for directions and places, such as \"opposite\" and \"on the corner\"", "Everyday vocabulary: travel, housing, bookings, services", "University vocabulary: assignments, research, deadlines", "Different ways to say the same thing, because the question rarely uses the speaker's exact words", "Following opinions: who agrees, who disagrees, who changes their mind"],
        practise: ["Listen to English every day, such as news, podcasts and talks, in different accents.", "Practise with each recording played once, as in the real test.", "Read the questions before the audio starts and guess what kind of word is missing."],
        example: { title: "Example: sentence completion", text: ["You hear: \"The museum opens at ten, but on Sundays we don't start until noon.\"", "Question: On Sundays the museum opens at ______. (One word only)"], answer: "noon. \"Ten\" is there to distract you: it is the time on other days." },
      },
      {
        id: "reading", name: "Reading", time: "60 minutes", questions: "40 questions in 3 sections",
        summary: "You read three texts, 2,150 to 2,750 words in total, and answer questions about them. They come from books, journals, magazines, newspapers and websites. You do not need to know the subject: the answers are in the text.",
        parts: [
          { part: "3 texts", what: "Topics of general interest to students. At least one text has a detailed argument, and some have diagrams or graphs.", amount: "40 questions in total" },
        ],
        types: [
          { type: "Multiple choice", task: "Choose one answer from four, or several from a longer list." },
          { type: "True, False, Not given", task: "Decide whether a statement matches the facts in the text." },
          { type: "Yes, No, Not given", task: "Decide whether a statement matches the writer's opinion." },
          { type: "Matching information", task: "Find which paragraph contains a detail, example or reason." },
          { type: "Matching headings", task: "Choose the heading that gives the main idea of each paragraph." },
          { type: "Matching features", task: "Match statements to people, dates or things in the text." },
          { type: "Matching sentence endings", task: "Choose the correct second half of a sentence." },
          { type: "Sentence completion", task: "Fill the gap with words from the text." },
          { type: "Summary, notes, table or flow chart", task: "Complete a short version of part of the text." },
          { type: "Diagram labels", task: "Label a diagram using a description in the text." },
          { type: "Short answers", task: "Answer questions about facts, with words from the text." },
        ],
        criteria: [],
        rules: ["Going over the word limit loses the mark.", "Use only what the text says, not what you already know.", "The 60 minutes include entering your answers. There is no extra time."],
        study: ["Skimming: reading fast to get the main idea", "Scanning: finding one name, number or word quickly", "The difference between \"False\" (the text says the opposite) and \"Not given\" (the text does not say)", "Telling a main idea from a supporting detail", "Academic vocabulary, and words with the same meaning", "How writers build an argument: claim, reason, example, contrast"],
        practise: ["Read one long article in English a day, and say its main idea in one sentence.", "Practise with a clock: about 20 minutes for each text is a simple plan.", "After each practice test, find the exact line that proves every answer you got wrong."],
        example: { title: "Example: True, False or Not given", text: ["Text: \"The bridge was finished in 1932, two years later than planned.\"", "1. The bridge opened on schedule.", "2. The bridge cost more than planned."], answer: "1 is False, because the text says it was late. 2 is Not given, because the text says nothing about cost." },
      },
      {
        id: "writing", name: "Writing", time: "60 minutes", questions: "2 tasks, both required",
        summary: "You write two answers in full sentences and a formal or neutral style. Task 2 counts twice as much as Task 1, so give it more time.",
        parts: [
          { part: "Task 1", what: "Describe a graph, table, chart or diagram in your own words", amount: "At least 150 words, about 20 minutes" },
          { part: "Task 2", what: "Write an essay about an opinion, argument or problem", amount: "At least 250 words, about 40 minutes" },
        ],
        types: [
          { type: "Task 1: graphs, charts, tables", task: "Report the main trends and compare the important numbers." },
          { type: "Task 1: process or diagram", task: "Describe the stages in order, or explain how something works." },
          { type: "Task 2: opinion", task: "Give your opinion and support it with reasons." },
          { type: "Task 2: discussion", task: "Compare different views, evidence or effects." },
          { type: "Task 2: problem", task: "Explain a problem and suggest a solution." },
        ],
        criteria: [
          { name: "Answering the task (task achievement / response)", meaning: "Whether you answer everything that is asked, with relevant points and examples." },
          { name: "Organisation (coherence and cohesion)", meaning: "Whether your ideas are in a logical order and linked clearly." },
          ...EXAMINER,
        ],
        rules: ["Notes or bullet points lose marks. Write connected paragraphs.", "Writing off the topic loses marks.", "Copying from another source is penalised severely.", "An answer that is too short may not show enough English for a high band."],
        study: ["Describing change and comparison: rise, fall, twice as many, the highest", "Writing an overview: the one or two main points of a chart", "Essay structure: introduction, main paragraphs, conclusion", "Giving a reason and an example for each point", "Linking words, such as however, therefore and for example, used only where they fit", "Grammar for writing: tenses, articles, complex sentences, punctuation"],
        practise: ["Write one Task 1 and one Task 2 each week with a timer.", "Spend the first few minutes of each task planning.", "Ask a teacher or a strong English user to check your work against the four marking points.", "Keep a list of your repeated mistakes and check for them at the end."],
        example: { title: "Example: a Task 2 question", text: ["\"Some people think university education should be free for everyone. To what extent do you agree or disagree?\""], answer: "A clear plan: say your opinion, give one reason with an example in each main paragraph, mention the other side, then sum up." },
      },
      {
        id: "speaking", name: "Speaking", time: "11 to 14 minutes", questions: "3 parts",
        summary: "You talk with a trained examiner, face to face or on a video call if you take IELTS Online. It is a conversation, not a machine. The test is recorded.",
        parts: [
          { part: "Part 1: Interview", what: "Questions about you: home, family, work, studies, interests", amount: "4 to 5 minutes" },
          { part: "Part 2: Long turn", what: "You get a card with a topic, 1 minute to prepare, then speak for up to 2 minutes", amount: "3 to 4 minutes" },
          { part: "Part 3: Discussion", what: "Deeper questions linked to your Part 2 topic", amount: "4 to 5 minutes" },
        ],
        types: [],
        criteria: [
          { name: "Fluency and coherence", meaning: "Whether you speak at a normal speed, without long pauses, in a logical order." },
          ...EXAMINER,
          { name: "Pronunciation", meaning: "Whether people can understand you without much effort. You do not need a British or American accent." },
        ],
        rules: ["Very short answers give the examiner little to mark. Add a reason or an example.", "If you do not know a word, explain it another way. That is part of what is tested."],
        study: ["Talking about yourself, your studies, your town and your plans", "Telling a story in the past tense", "Giving and explaining an opinion", "Comparing, and talking about the future or what might happen", "Clear word stress and sentence rhythm"],
        practise: ["Speak English for a few minutes every day, even alone.", "Record a 2-minute talk on your phone, listen back, and note where you stop.", "Practise making notes in 1 minute, then talking from them.", "Do not memorise full answers. Practise ideas and words instead."],
        example: { title: "Example: a Part 2 card", text: ["Describe a teacher who helped you. You should say:", "who the teacher was, what they taught, how they helped you, and explain why you still remember them."], answer: "Use your minute to write one or two words for each point, then speak about each point in turn." },
      },
    ],
    schedule: [
      { order: "1", section: "Listening", time: "About 30 minutes", work: "4 recordings, 40 questions" },
      { order: "2", section: "Reading", time: "60 minutes", work: "3 texts, 40 questions" },
      { order: "3", section: "Writing", time: "60 minutes", work: "2 tasks: 150 and 250 words" },
      { order: "4", section: "Speaking", time: "11 to 14 minutes", work: "3 parts with an examiner" },
    ],
    scheduleNote: "The total test time is 2 hours 45 minutes. Listening, Reading and Writing are done together in one session of 2 hours 40 minutes, with no breaks. Speaking is a separate conversation, so check its time in your booking.",
    ways: [
      { name: "IELTS on computer", where: "At a test centre", writing: "You type", speaking: "Face to face", results: "1 to 5 days" },
      { name: "Computer, Writing on Paper", where: "At a test centre, in some countries", writing: "You write with a pen", speaking: "Face to face", results: "Within 5 days" },
      { name: "IELTS Online", where: "At home, in some countries", writing: "You type", speaking: "Video call", results: "6 to 8 days" },
    ],
    waysNote: "The questions, timing and marking are the same in all three. The old test fully on paper ended in 2026. Before you choose IELTS Online, ask your university: some, such as the University of Manchester, do not accept it, and it cannot be used for a UK visa.",
    testDay: ["Bring the same ID you used to book. With the wrong ID you cannot take the test.", "Leave early enough to arrive without rushing.", "Eat, drink and use the toilet before you go in, because there are no breaks.", "Water is allowed in a clear bottle. Food is not.", "Phones, watches and bags stay outside the test room. There is a clock in the room.", "For IELTS Online, install the software before the day and log in early."],
    fees: [
      { country: "Australia", local: "A$490", usd: "US$320" },
      { country: "Bangladesh", local: "BDT 31,100", usd: "US$250" },
      { country: "Brazil", local: "R$ 1,460", usd: "US$260" },
      { country: "Canada", local: "CA$361 plus tax", usd: "US$250" },
      { country: "China", local: "¥1,990", usd: "US$295" },
      { country: "Germany", local: "€286", usd: "US$305" },
      { country: "India", local: "₹19,000 if you book by 31 December 2026, then ₹20,900", usd: "US$205, then US$225" },
      { country: "Indonesia", local: "Rp 3,600,000", usd: "US$195" },
      { country: "Japan", local: "¥29,700", usd: "US$185" },
      { country: "Nepal", local: "NPR 36,000", usd: "US$240" },
      { country: "Nigeria", local: "₦266,000", usd: "US$190" },
      { country: "Pakistan", local: "PKR 75,600", usd: "US$275" },
      { country: "Philippines", local: "₱14,470", usd: "US$225" },
      { country: "Saudi Arabia", local: "SAR 1,705", usd: "US$455" },
      { country: "South Korea", local: "₩347,000", usd: "US$260" },
      { country: "Turkey", local: "₺12,000", usd: "US$230" },
      { country: "United Arab Emirates", local: "AED 1,590", usd: "US$435" },
      { country: "United Kingdom", local: "£265 (London)", usd: "US$340" },
      { country: "United States", local: "US$340", usd: "US$340" },
      { country: "Vietnam", local: "₫4,664,000", usd: "US$180" },
    ],
    feesNote: "You pay the price of the country where you take the test. India's price is from the official IDP India page on 27 December 2026. The other prices were reported from official test centre pages in October 2026 and can differ between centres. US dollar amounts are rounded.",
    extraFees: [
      { what: "Changing your test date", when: "If you cannot make the date. Ask early: close to the test it can count as a cancellation.", india: "₹4,750" },
      { what: "One Skill Retake", when: "If only one section was too low.", india: "₹12,650, or ₹13,900 from 1 January 2027" },
      { what: "Re-mark (Enquiry on Results)", when: "If you think your score is wrong. You get the money back if your band changes.", india: "₹14,250" },
    ],
    scoreSteps: [
      { title: "Each section gets its own band", text: "Listening, Reading, Writing and Speaking are each scored from 0 to 9, in whole or half bands such as 6.0 or 6.5." },
      { title: "The four bands are averaged", text: "Add the four bands and divide by four. Every section counts the same." },
      { title: "The average is rounded", text: "It goes to the nearest half band. An average ending in .25 goes up to the next half band, and .75 goes up to the next whole band." },
    ],
    marks: [
      { band: "8", listening: "35", reading: "35" },
      { band: "7", listening: "30", reading: "30" },
      { band: "6", listening: "23", reading: "23" },
      { band: "5", listening: "16", reading: "15" },
    ],
    overall: [
      { listening: "6.5", reading: "6.5", writing: "5.0", speaking: "7.0", average: "6.25", band: "6.5" },
      { listening: "4.0", reading: "3.5", writing: "4.0", speaking: "4.0", average: "3.875", band: "4.0" },
      { listening: "6.5", reading: "6.5", writing: "5.5", speaking: "6.0", average: "6.125", band: "6.0" },
    ],
    bands: [
      { band: "9", level: "Expert", meaning: "You use English fully: accurate, fluent, with complete understanding." },
      { band: "8", level: "Very good", meaning: "Only occasional mistakes. You handle complex arguments well." },
      { band: "7", level: "Good", meaning: "Some mistakes, but you generally handle complex language and detailed reasoning." },
      { band: "6", level: "Competent", meaning: "Effective English despite some mistakes, best in familiar situations." },
      { band: "5", level: "Modest", meaning: "You understand the overall meaning in most situations, but make many mistakes." },
      { band: "4", level: "Limited", meaning: "You manage only in familiar situations." },
      { band: "3", level: "Extremely limited", meaning: "You understand only general meaning in very familiar situations." },
      { band: "2", level: "Intermittent", meaning: "You have great difficulty understanding English." },
      { band: "1", level: "Non-user", meaning: "You know only a few separate words." },
      { band: "0", level: "Did not attempt", meaning: "You did not answer the questions." },
    ],
    targets: [
      { where: "University of Toronto, Canada (bachelor's)", overall: "6.5", each: "6.0", source: "https://future.utoronto.ca/apply/english-language-requirements/" },
      { where: "TU Delft, Netherlands (master's)", overall: "7.0", each: "6.5", source: "https://www.tudelft.nl/en/education/admission-and-application/msc-international-diploma/admission-requirements" },
      { where: "UK student visa, degree level", overall: "No overall band set", each: "5.5", source: "https://ielts.org/take-a-test/test-types/ielts-tests-for-uk-visas-and-immigration" },
    ],
    after: [
      { title: "Send your result", text: "You get a Test Report Form with your overall band and four section bands. Ask your test centre to send it to your universities, or upload it if they allow that." },
      { title: "Use it within 2 years", text: "IELTS recommends that results are treated as valid for 2 years. Check that yours will still be valid when your course or visa asks for it." },
      { title: "One section too low?", text: "You may retake just that section with One Skill Retake, once, within 60 days of your test. It is only for tests on computer at a centre that offers it. Not every university accepts it: Toronto does not, TU Delft does." },
      { title: "Think the score is wrong?", text: "Ask your test centre for an Enquiry on Results. A senior examiner marks it again, in up to 21 days. The fee is refunded if your band changes." },
      { title: "Need a better score overall?", text: "You can take the full test again whenever you feel ready. Improve first: the score rarely changes without more practice." },
    ],
    steps: [
      { title: "Find the band you need", text: "Open your course page and write down the overall band, the lowest band allowed in each section, and the last date for results." },
      { title: "Check which IELTS", text: "For a degree it is usually IELTS Academic. Ask whether the university accepts IELTS Online, and whether your visa needs IELTS for UKVI." },
      { title: "Test your level", text: "Try a free official practice test. Compare your marks with the table under Scores." },
      { title: "Prepare", text: "Spend most of your time on your weakest section, using the study lists under Syllabus." },
      { title: "Book your test", text: "Choose a centre and date on the official website, enter your name exactly as on your ID, and pay. Leave time for a second try before your deadline." },
      { title: "Take the test", text: "Bring the ID you booked with. Results take 1 to 5 days on computer." },
      { title: "Send your result", text: "Share it with your universities, and keep a copy for your visa." },
    ],
    links: [
      { label: "Free official practice questions", url: "https://ielts.org/take-a-test/preparation-resources/sample-test-questions" },
      { label: "Free IELTS Trial Test", url: "https://ielts.org/take-a-test/preparation-resources/ielts-trial-test" },
      { label: "Search who accepts IELTS", url: "https://ielts.org/take-a-test/why-choose-ielts/who-accepts-ielts" },
    ],
    faq: [
      { q: "Can I fail IELTS?", a: "No. Everyone gets a band from 0 to 9. What matters is whether it meets the band your university asks for." },
      { q: "What IELTS score do I need?", a: "Your university decides, and it can differ by course. Many ask for an overall band and a lowest band for each section, such as 6.5 overall with no section below 6.0. Always check your course page." },
      { q: "Is IELTS on computer or on paper?", a: "On computer. The full paper test ended in 2026. In some countries you can still write the Writing section by hand. Speaking is always with a person." },
      { q: "How long does IELTS take?", a: "2 hours 45 minutes: Listening about 30 minutes, Reading 60, Writing 60, and Speaking 11 to 14." },
      { q: "When do I get my results?", a: "1 to 5 days after a test on computer, and 6 to 8 days after IELTS Online." },
      { q: "How many times can I take IELTS?", a: "As often as you like, but you pay the full fee each time." },
      { q: "Can I retake only one section?", a: "Yes, where One Skill Retake is offered. You can do it once, within 60 days of your test. Check first that your university accepts it." },
      { q: "Will my accent lower my score?", a: "Not by itself. Examiners check whether you are easy to understand." },
      { q: "Is the Academic test harder than General Training?", a: "Listening and Speaking are the same. The Academic Reading texts can be harder, but you usually need fewer correct answers for the same band." },
      { q: "I have a disability or health condition. Can I get help?", a: "Yes. Extra time, large print, Braille and other support are available. Contact your test centre at least six weeks before the test." },
    ],
    sources: [
      "https://ielts.org/take-a-test/test-types/ielts-academic-test",
      "https://ielts.org/take-a-test/your-results/ielts-scoring-in-detail",
      "https://ielts.org/take-a-test/why-choose-ielts/ways-to-take-ielts",
      "https://ielts.org/take-a-test/preparation-resources/on-test-day",
      "https://ielts.org/take-a-test/booking-your-test/one-skill-retake",
      "https://ielts.org/take-a-test/booking-your-test/cancellations-refunds-remarks-transfers",
      "https://ielts.org/take-a-test/booking-your-test/access-arrangements",
      "https://ieltsidpindia.com/information/test-fee",
      "https://lingoleap.ai/ielts/fees",
      "https://www.manchester.ac.uk/study/international/admissions/language-requirements/",
    ],
  },
};
