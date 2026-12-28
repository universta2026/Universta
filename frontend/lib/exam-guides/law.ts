import { guide, sec, type ExamGuide } from "./build";

// Facts: read on 28 December 2026 from the pages in each guide's `sources`. `study`, `practise` and `example` are written by us.
export const law: Record<string, ExamGuide> = {
  lsat: guide({
    intro: ["The LSAT is the exam for law school in the USA and Canada. All approved US law schools accept it.", "It does not test law. It tests how well you read difficult texts and judge arguments.", "In the USA you study law after a bachelor's degree. The degree is called JD."],
    need: [["You want to do a JD in the USA or Canada", "Usually yes. Some schools also accept the GRE."], ["You already have a law degree and want an LLM", "Usually no. LLM programs mostly ask for an English test."], ["You want to study law in the UK", "No. Some universities use the LNAT."], ["You have no bachelor's degree yet", "You can take it, but you need the degree to start a JD."]],
    versions: [["Until June 2027", "People who take the test before August 2027", "Four sections of 35 minutes. One does not count."], ["From August 2027", "People who take it later", "Three longer sections. Questions that do not count are mixed in. The skills and types of question stay the same."]],
    sections: [
      sec("Logical Reasoning", "35 minutes for each section", "2 scored sections, 50 scored questions together", "Short arguments with one question each. This is about two thirds of your score.", {
        parts: [["Scored sections", "One question for each short argument", "2 sections"]],
        types: [["Assumption", "What must be true for the argument to work?"], ["Strengthen or weaken", "What makes the argument better or worse?"], ["Flaw", "What is wrong with the argument?"], ["Must be true", "What follows from these facts?"], ["Same structure", "Which argument is built in the same way?"]],
        study: ["Conclusion, reasons and assumption", "\"If ... then\" statements and what they do not say", "Typical mistakes: cause and effect, too small a sample, \"all\" and \"some\""],
        practise: ["Find the conclusion before you look at the answers.", "Check each wrong answer afterwards and say why it is wrong.", "You have about 84 seconds for each question."],
        example: ["Example: a flaw question", ["\"Every person who passed the course bought the book. So if you buy the book, you will pass.\" What is wrong?"], "It turns the statement around. All who passed bought the book, but others may have bought it and failed."],
      }),
      sec("Reading Comprehension", "35 minutes", "1 scored section, 27 questions", "Four long, difficult texts from law, science, arts and society. One of them is a pair of short texts.", {
        parts: [["Four texts", "Main idea, purpose, details, attitude, comparison", "27 questions"]],
        study: ["Structure of a text: claim, support, objection", "The author's attitude", "Comparing two texts on one topic"],
        practise: ["Read long articles and note the job of each paragraph.", "Plan about 8 to 9 minutes for each text."],
      }),
      sec("Unscored section", "35 minutes", "One more section", "One of the four sections does not count. LSAC uses it to try out new questions. You cannot tell which one it is.", {
        parts: [["Trial section", "Logical Reasoning or Reading Comprehension", "1 section"]],
        study: ["Nothing extra"],
        practise: ["Work as hard as in the other sections, because you do not know which one it is.", "Practise with four sections, so you get used to the length."],
      }),
      sec("Argumentative Writing", "Taken online on another day", "1 essay, not scored", "You take a position on a question and defend it. Schools can read your essay.", {
        parts: [["Essay", "You get a question and three or four opinions on it", "1 essay"]],
        criteria: [["Position", "Whether your view is clear."], ["Support", "Whether you give reasons and deal with other views."], ["Clarity", "Whether the essay is easy to read."]],
        marking: "It gets no score. Law schools receive it with your application.",
        rules: ["If you take the LSAT for the first time, you see your score only after your essay is done and approved."],
        study: ["A clear plan", "Answering the strongest argument against you"],
        practise: ["Write two or three practice essays on a computer."],
      }),
    ],
    schedule: [["Section 1", "35 minutes", "Logical Reasoning or Reading Comprehension"], ["Section 2", "35 minutes", "Logical Reasoning or Reading Comprehension"], ["Section 3", "35 minutes", "Logical Reasoning or Reading Comprehension"], ["Section 4", "35 minutes", "Logical Reasoning or Reading Comprehension"], ["Argumentative Writing", "Another day", "1 essay online"]],
    scheduleNote: "That is 2 hours 20 minutes plus a short break. The order is different for each person. From August 2027 there is one Reading section of 52 minutes (40 questions) and two Logical Reasoning sections of 45 minutes (32 questions each).",
    ways: [["At a test centre", "At a Prometric centre", "On the centre's computer", "About 3 weeks"], ["Online, only by exception", "At home, if LSAC agrees", "On your computer, watched online", "About 3 weeks"]],
    waysNote: "Since August 2026 nearly everyone goes to a test centre. You can ask to test online only for a few reasons, such as a disability, or living more than 180 miles from a centre in the USA or Canada.",
    testDay: ["Bring the ID you registered with.", "You can use scratch paper under the rules of LSAC.", "Answer every question. Wrong answers do not lose points.", "Do the essay early. It opens 8 days before the test."],
    fees: [["LSAT with the essay", "US$253", "US$253"], ["Document service (CAS)", "US$219", "US$219"], ["Report to each law school", "US$45", "US$45"]],
    feesNote: "August 2026 to June 2027. Most applicants need all three.",
    extraFees: [["Score Preview", "See your score before you decide to keep it, if you sign up before the test", "US$46"], ["Changing your date", "Free until the registration deadline, then", "US$153 to 253"], ["Checking your score", "If you think it is wrong", "US$150"]],
    scoreSteps: [["Your right answers are counted", "All questions count the same."], ["The number is changed to a scale", "From 120 to 180, so that all test dates can be compared."], ["You also see a percentile", "It shows what share of test takers scored lower than you."]],
    after: [["Get your score on a fixed date", "About 3 weeks after the test. For January 2027 it is 3 February."], ["Schools see your results", "They receive your valid scores of the last 5 testing years, not only the best one."], ["Take it again if you need to", "At most five times in the current period since July 2021, and seven times in your life."]],
    steps: [["Look up your law schools", "Their middle score, and whether they accept the LSAT, the GRE or both."], ["Create an LSAC account", "You use it for the test and the applications."], ["Do a free practice test", "On LSAC's practice website."], ["Prepare for three to six months", "Timed practice, then a careful look at each mistake."], ["Register", "The deadline is about 6 weeks before the test. The next ones are 1 December for January 2027 and 29 December 2026 for February 2027."], ["Take the test and write the essay", "Then send your applications. Many schools read them as they arrive, so apply early."]],
    faq: [["What is a good LSAT score?", "One at or above the middle score of your law school. Schools publish it every year."], ["Are there still logic games?", "No. They were removed in August 2024, so older books are partly out of date."], ["LSAT or GRE for law?", "All approved US law schools take the LSAT. Only some take the GRE."], ["Do I need it for an LLM?", "Usually not."], ["How long is it valid?", "Schools can see it for up to 5 testing years after the year you took it."]],
    sources: ["https://www.lsac.org/lsat/about/types-lsat-questions", "https://www.lsac.org/lsat/lsat-scoring", "https://www.lsac.org/lsat/register-lsat/lsat-cas-fees", "https://www.lsac.org/lsat/lsat-dates-deadlines-score-release-dates", "https://www.lsac.org/lsat/frequently-asked-questions-about-lsat", "https://www.lsac.org/lsat/about/lsat-remote-testing-distance-exceptions", "https://www.lsac.org/lsat-will-look-little-different-starting-august-2027"],
  }),

  lnat: guide({
    intro: ["The LNAT is a test for a bachelor's degree in law. A group of UK universities uses it, among them Oxford, Cambridge, UCL, LSE and King's College London.", "It does not test law. It tests how well you read and argue.", "You can take it only once a year, and each university has its own deadline."],
    need: [["You want to study law at a university in the LNAT group", "Yes. The list is on the LNAT website."], ["You want to study law at another UK university", "Usually no."], ["You want to study law in the USA", "No. You need the LSAT, after a bachelor's degree."], ["You are applying to the Singapore University of Social Sciences", "It uses the LNAT too, with its own dates."]],
    sections: [
      sec("Section A: multiple choice", "95 minutes", "42 questions", "Twelve texts that argue something, with 3 or 4 questions on each.", {
        parts: [["Twelve texts", "Meaning, argument, assumption and tone", "42 questions"]],
        rules: ["You can go back inside Section A, but not after you start Section B."],
        study: ["Main argument and conclusion", "What the writer takes for granted", "Fact or opinion", "Exact meaning of words"],
        practise: ["Read a good newspaper every day and ask: what does the writer want me to believe, and why?", "Plan about 8 minutes for each text with its questions.", "Do the free practice tests on the LNAT website."],
        example: ["Example: find the assumption", ["\"Cycling has increased since the new lanes opened. The lanes have clearly made people healthier.\""], "It assumes that the new cyclists did not exercise before. If they only changed from running to cycling, they may not be healthier."],
      }),
      sec("Section B: essay", "40 minutes", "1 essay from 3 topics", "You choose one question and argue for your view. It gets no score, but universities read it.", {
        parts: [["Essay", "Choose one of three questions on general topics", "1 essay"]],
        criteria: [["Argument", "Whether you take a clear position and defend it."], ["Other views", "Whether you deal with the best argument against you."], ["Clear English", "Whether it is well built and easy to read."]],
        marking: "The test centre does not mark it. Each university reads it in its own way, and some talk about it in the interview.",
        rules: ["Do not end the review screen before your essay is finished."],
        study: ["Planning an argument in 5 minutes", "Defining the words of the question", "General topics: freedom, law, media, education"],
        practise: ["Write one essay a week in 40 minutes. A short, clear essay is better than a long one.", "Ask a teacher to argue against you."],
        example: ["Example: an essay topic", ["\"Should voting be compulsory?\""], "Say yes or no in the first lines. Give two or three reasons, answer the strongest objection, and conclude."],
      }),
    ],
    scheduleNote: "The test takes 2 hours 15 minutes.",
    testDay: ["Bring the ID named in your confirmation.", "Arrive early at the test centre.", "Answer every question in Section A.", "Keep 5 minutes at the end of Section B to check your essay."],
    feesIntro: "The price depends on where the test centre is, not on your nationality.",
    fees: [["Centres in the UK and EU", "£75", "About US$95"], ["Centres in other countries", "£120", "About US$155"]],
    feesNote: "In some countries, such as Nigeria, Pakistan and Bangladesh, you pay with a voucher. Ask for it early.",
    scoreSteps: [["Section A gives your score", "One mark for each right answer, out of 42."], ["The essay is not in the score", "Universities receive it with your score."], ["There is no pass mark", "Each university decides how much the test counts."]],
    after: [["Universities get your result first", "From 21 October, then within 24 hours of each test."], ["You get it later", "In the middle of February if you test by 26 January. Later tests: the middle of August."], ["Use it only this year", "If you apply again next year, you take it again."]],
    steps: [["Check the list of universities", "And the deadline of each one."], ["Create an account", "Registration for 2027 entry opened on 1 August 2026. Testing began on 1 September."], ["Book your place", "For Oxford and Cambridge: book by 15 September and test by 15 October 2026."], ["Test in time for the others", "KCL, LSE and UCL: by 31 December 2026. Most others: book by 20 January and test by 25 January 2027. Bristol and Durham have their own dates."], ["Prepare", "Practice tests, newspapers and essays. LNAT itself does not recommend paid courses."], ["Send your UCAS application", "You can do this before or after the test."]],
    faq: [["Do I need to know about law?", "No."], ["Can I take it twice?", "Not in the same year. The second result would not count."], ["What is a good score?", "It changes every year. The LNAT website and some universities publish averages."], ["Can I take it in my country?", "Probably. It is held at Pearson VUE centres in many countries."], ["Does a wrong answer lose marks?", "The score is the number of right answers out of 42, so do not leave anything empty."]],
    sources: ["https://lnat.ac.uk/what-is-lnat/test-format/", "https://lnat.ac.uk/what-is-lnat/", "https://lnat.ac.uk/registration/dates-and-deadlines/", "https://lnat.ac.uk/registration/paying-for-your-test/", "https://lnat.ac.uk/results/", "https://lnat.ac.uk/how-to-prepare/"],
  }),
};
