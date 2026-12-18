import { accountRequest } from "@/features/auth/profile";
import chapter from "../../../../content/curricula/python/level-1/premiers-programmes.json";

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
export type Progress = Draft & {
  completed: boolean;
  feedback: Feedback | null;
};

export async function loadProgress(): Promise<Progress[] | null> {
  const result = await accountRequest("lessons/progress", "GET");
  return result.ok ? result.json() : null;
}

export function nextLesson(rows: Progress[]) {
  const unfinished = chapter.lessons.filter(
    ({ id }) => !rows.some((row) => row.lesson === id && row.completed),
  );
  const last = rows.find((row) => !row.completed);
  const lesson =
    unfinished.find(({ id }) => id === last?.lesson) ?? unfinished[0];
  if (!lesson) return null;
  return {
    title: lesson.title,
    href: `/dashboard/lessons?lesson=${lesson.id}#${last?.section ?? "lesson-title"}`,
  };
}
