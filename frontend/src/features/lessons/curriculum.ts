import first from "../../../../content/curricula/python/level-1/premiers-programmes.json";
import second from "../../../../content/curricula/python/level-1/texte-et-interaction.json";

export const chapters = [first, second];
export const lessons = chapters.flatMap((chapter) =>
  chapter.lessons.map((lesson, index) => ({
    ...lesson,
    chapter: chapter.title,
    index,
  })),
);
export type Lesson = (typeof lessons)[number];
