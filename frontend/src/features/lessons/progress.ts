import { accountRequest } from "@/features/auth/profile";
import { lessons } from "./curriculum";
import type { Skill, Mastery } from "./mastery";

export type Feedback = {
  status: "correct" | "incorrect" | "partial" | "unsupported";
  message: string;
};

export type Draft = {
  lesson: string;
  code: string;
  checked: boolean;
  answer: number | null;
  section: string;
  caret: number;
  revision: number;
};
export type Practice = {
  mode: "review" | "transfer" | "example" | "done" | "retry";
  message: string;
  item?: string;
  code?: string;
  input?: string | null;
};

export type Step = {
  action:
    | "clarify"
    | "hint"
    | "example"
    | "prerequisite"
    | "retry"
    | "quiz"
    | "revisit"
    | "advance"
    | "review"
    | "transfer";
  reason: string;
  target: string;
  explanation: string;
};

export type Progress = Draft & {
  step: Step | null;
  mastery: Skill | null;
  practice: Practice | null;
  completed: boolean;
  feedback: Feedback | null;
};

export async function loadProgress(): Promise<Progress[] | null> {
  const result = await accountRequest("lessons/progress", "GET");
  return result.ok ? result.json() : null;
}

export async function loadMastery(): Promise<Mastery | null> {
  const result = await accountRequest("lessons/mastery", "GET");
  return result.ok ? result.json() : null;
}

export async function loadAdvanced(
  level: number,
): Promise<Pick<Mastery, "training" | "progress"> | null> {
  const result = await accountRequest(`lessons/advanced?level=${level}`, "GET");
  return result.ok ? result.json() : null;
}

export function nextLesson(
  rows: Mastery["progress"],
  course: { id: string; title: string; chapter: string }[] = lessons,
) {
  const unfinished = course.filter(
    ({ id }) => !rows.some((row) => row.lesson === id && row.completed),
  );
  const lesson = unfinished[0];
  const last = rows.find((row) => row.lesson === lesson?.id);
  if (!lesson) return null;
  return {
    chapter: lesson.chapter,
    title: lesson.title,
    href: `/dashboard/lessons?lesson=${lesson.id}#${last?.section ?? "lesson-title"}`,
  };
}
