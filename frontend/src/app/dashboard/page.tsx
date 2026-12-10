import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { loadExercises } from "@/features/exercises/exercise-section";
import { loadActivity } from "@/features/exercises/activity";
import { ActivityOverview } from "@/features/exercises/activity-overview";
import { hasPythonLessons } from "@/features/lessons/access";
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
  const bank = language ? await loadExercises(language) : [];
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
      {hasPythonLessons(attempt, profile.preferred_language) && (
        <section className="dashboard-start" aria-labelledby="lessons-title">
          <div>
            <h2 id="lessons-title">Leçons</h2>
            <p>Aucune leçon terminée.</p>
          </div>
          <Link href="/dashboard/lessons" className="button">
            Commencer les leçons
          </Link>
        </section>
      )}
    </main>
  );
}
