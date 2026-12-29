import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { loadExercises } from "@/features/exercises/exercise-section";
import { loadActivity } from "@/features/exercises/activity";
import { ActivityOverview } from "@/features/exercises/activity-overview";
import { hasPythonLessons } from "@/features/lessons/access";
import {
  loadMastery,
  loadProgress,
  nextLesson,
} from "@/features/lessons/progress";
import { MasteryOverview } from "@/features/lessons/mastery";
import { ChapterProgress } from "@/features/lessons/chapter-progress";
import { chapters } from "@/features/lessons/curriculum";
import Link from "next/link";
export const metadata = { title: "Tableau de bord" };
export default async function Dashboard() {
  const session = await account();
  if (!session) return null;
  const { profile } = session;
  const [{ attempt, error: diagnosticError }, activity] = await Promise.all([
    loadDiagnostic(),
    loadActivity(),
  ]);
  const language = attempt?.completed
    ? (profile.preferred_language ?? attempt.language)
    : null;
  const lessons = hasPythonLessons(attempt, profile.preferred_language);
  const [bank, mastery] = await Promise.all([
    language ? loadExercises(language) : [],
    lessons ? loadMastery() : null,
  ]);
  const progress = mastery?.progress ?? (lessons ? await loadProgress() : null);
  const next = progress && nextLesson(progress);
  const challengeIndex =
    activity && bank.length
      ? Math.floor(Date.parse(activity.today) / 86400000) % bank.length
      : 0;
  const challenge = bank[challengeIndex];

  return (
    <main id="main" className="container dashboard-main">
      <div className="dashboard-intro">
        <h1>Votre espace d’apprentissage</h1>
      </div>

      {activity ? (
        <ActivityOverview
          activity={activity}
          challenge={challenge}
          unavailable={Boolean(
            diagnosticError || (attempt?.completed && !bank.length),
          )}
        />
      ) : (
        <p role="status">Statistiques temporairement indisponibles.</p>
      )}
      {lessons && (
        <section className="dashboard-start" aria-labelledby="lessons-title">
          <div>
            <h2 id="lessons-title">Leçons</h2>
            {progress ? (
              <>
                {chapters.map((chapter) => (
                  <div key={chapter.title}>
                    <p>
                      {chapter.title}
                      {progress.length && next?.chapter === chapter.title
                        ? ` · ${next.title}`
                        : ""}
                    </p>
                    <ChapterProgress
                      chapter={chapter}
                      completed={progress
                        .filter((row) => row.completed)
                        .map((row) => row.lesson)}
                    />
                    {chapter.lessons.map(({ id, title }) => {
                      const stats = mastery?.training?.[id];
                      return (
                        stats && (
                          <p key={id}>
                            {title} · {stats.correct}/{stats.total} au premier
                            essai (
                            {Math.round((100 * stats.correct) / stats.total)} %)
                            {stats.score !== null &&
                              ` · Épreuve réussie avec ${stats.score}/5 (${stats.score * 20} %)`}
                          </p>
                        )
                      );
                    })}
                  </div>
                ))}
              </>
            ) : (
              <p>Progression indisponible. Rechargez la page pour réessayer.</p>
            )}
          </div>
          <Link
            href={progress?.length && next ? next.href : "/dashboard/lessons"}
            className="button"
            prefetch={false}
          >
            {!progress
              ? "Ouvrir les leçons"
              : !progress.length
                ? "Commencer les leçons"
                : next
                  ? "Continuer mon apprentissage"
                  : "Revoir les chapitres"}
          </Link>
        </section>
      )}
      {lessons &&
        (mastery ? (
          <MasteryOverview profile={mastery} />
        ) : (
          <p role="status">Bilan des notions indisponible pour le moment.</p>
        ))}
    </main>
  );
}
