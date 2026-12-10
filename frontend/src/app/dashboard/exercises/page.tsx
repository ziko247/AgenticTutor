import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { languages } from "@/lib/languages";
import { Practice } from "@/features/exercises/practice";
import { loadExercises } from "@/features/exercises/exercise-section";
import { loadActivity } from "@/features/exercises/activity";
import { suggestedExplanation } from "@/features/exercises/styles";
import Link from "next/link";
export const metadata = { title: "Exercices" };
export default async function Exercises({
  searchParams,
}: {
  searchParams: Promise<{ challenge?: string }>;
}) {
  const session = await account();
  if (!session) return null;
  const { profile } = session;
  const [{ attempt, error: diagnosticError }, activity, params] =
    await Promise.all([loadDiagnostic(), loadActivity(), searchParams]);
  const language = attempt?.completed
    ? (profile.preferred_language ?? attempt.language)
    : null;
  const bank = language ? await loadExercises(language) : [];
  const challengeIndex =
    activity && bank.length
      ? Math.floor(Date.parse(activity.today) / 86400000) % bank.length
      : 0;
  const initialIndex =
    activity && params.challenge === activity.today ? challengeIndex : 0;
  return (
    <main id="main" className="container dashboard-main">
      <Link href="/dashboard" className="text-link">
        Retour au tableau de bord
      </Link>
      <section className="dashboard-upcoming" aria-labelledby="exercise-title">
        <h2 id="exercise-title" tabIndex={-1}>
          Exercices
        </h2>
        {diagnosticError ? (
          <p>Votre parcours est temporairement indisponible.</p>
        ) : attempt?.completed &&
          (attempt.score !== null || attempt.placement_level === 1) ? (
          bank.length && language ? (
            <Practice
              key={language + initialIndex}
              exercises={bank}
              language={languages[language].label}
              languageCode={language}
              initialIndex={initialIndex}
              completed={activity?.completed ?? []}
              recommended={
                attempt.score === null
                  ? "steps"
                  : suggestedExplanation(attempt.score)
              }
            />
          ) : (
            <p>Exercices temporairement indisponibles.</p>
          )
        ) : (
          <p>
            Terminez votre diagnostic pour ouvrir les exercices de votre
            parcours.
          </p>
        )}
      </section>
    </main>
  );
}
