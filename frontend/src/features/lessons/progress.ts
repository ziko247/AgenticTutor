import { accountRequest } from "@/features/auth/profile";
import { lessons } from "./curriculum";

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

export type Progress = Draft & {
  practice: Practice | null;
  completed: boolean;
  feedback: Feedback | null;
};

export async function loadProgress(): Promise<Progress[] | null> {
  const result = await accountRequest("lessons/progress", "GET");
  return result.ok ? result.json() : null;
}

export function nextLesson(rows: Progress[]) {
  const unfinished = lessons.filter(
    ({ id }) => !rows.some((row) => row.lesson === id && row.completed),
  );
  const last = rows.find((row) => !row.completed);
  const lesson =
    unfinished.find(({ id }) => id === last?.lesson) ?? unfinished[0];
  if (!lesson) return null;
  return {
    chapter: lesson.chapter,
    title: lesson.title,
    href: `/dashboard/lessons?lesson=${lesson.id}#${last?.section ?? "lesson-title"}`,
  };
}
