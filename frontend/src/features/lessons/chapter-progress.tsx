export function ChapterProgress({
  chapter,
  completed,
}: {
  chapter: { title: string; lessons: { id: string }[] };
  completed: string[];
}) {
  const count = chapter.lessons.filter((lesson) =>
    completed.includes(lesson.id),
  ).length;
  const total = chapter.lessons.length;
  return (
    <div className="chapter-progress" role="status">
      <span>
        {count}/{total} {count === 1 ? "leçon terminée" : "leçons terminées"}
      </span>
      <progress
        aria-label={`Progression du chapitre ${chapter.title}`}
        value={count}
        max={total}
      />
    </div>
  );
}
