import chapter from "../../../../content/curricula/python/level-1/premiers-programmes.json";
export function ChapterProgress({ count }: { count: number }) {
  const total = chapter.lessons.length;
  return (
    <div className="chapter-progress" role="status">
      <span>
        {count}/{total} {count === 1 ? "leçon terminée" : "leçons terminées"}
      </span>
      <progress
        aria-label="Progression du chapitre"
        value={count}
        max={total}
      />
    </div>
  );
}
