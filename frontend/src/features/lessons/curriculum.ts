import first from "../../../../content/curricula/python/level-1/premiers-programmes.json";
import second from "../../../../content/curricula/python/level-1/texte-et-interaction.json";

import intermediate from "../../../../content/curricula/python/level-2/course.json";
import advanced from "../../../../content/curricula/python/level-3/course.json";

function buildCourse(level: number) {
  const chapters = level === 2 ? intermediate.chapters : advanced.chapters;
  const lessons = chapters.flatMap((chapter) =>
    chapter.lessons.map((lesson, index) => ({
      ...lesson,
      chapter: chapter.title,
      index,
    })),
  );

  return { chapters, lessons };
}
const courses = [buildCourse(2), buildCourse(3)];
export function courseFor(level: number) {
  return courses[level - 2];
}
export type StructuredLesson = ReturnType<typeof courseFor>["lessons"][number];
export const chapters = [first, second];
export const lessons = chapters.flatMap((chapter) =>
  chapter.lessons.map((lesson, index) => ({
    ...lesson,
    chapter: chapter.title,
    index,
  })),
);
export type Lesson = (typeof lessons)[number];
