// Full student guides, by exam slug. ExamView shows these in place of the short facts of lib/exam-details.ts.
import type { ExamGuide } from "./build";
import { english } from "./english";
import { health } from "./health";
import { ielts } from "./ielts";
import { language } from "./language";
import { law } from "./law";
import { postgraduate } from "./postgraduate";
import { undergraduate } from "./undergraduate";

export type { ExamGuide } from "./build";

export const EXAM_GUIDES: Record<string, ExamGuide> = { ielts, ...undergraduate, ...postgraduate, ...english, ...language, ...health, ...law };
