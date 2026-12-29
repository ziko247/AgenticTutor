import Link from "next/link";
import { redirect } from "next/navigation";
import { account } from "@/features/auth/account";
import { accountRequest } from "@/features/auth/profile";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { hasPythonLessons } from "@/features/lessons/access";
import { LevelTest } from "@/features/lessons/level-test";
import "@/styles/lessons.css";

export const metadata = { title: "Évaluation de niveau Python" };

export default async function LevelTestPage() {
  const [session, { attempt }] = await Promise.all([
    account(),
    loadDiagnostic(),
  ]);
  if (
    !session ||
    !attempt?.current_level ||
    !hasPythonLessons(attempt, session.profile.preferred_language)
  )
    redirect("/dashboard");
  const level = attempt.current_level;
  const result = await accountRequest("lessons/level-test", "POST", { level });
  return (
    <main className="container lessons-page">
      <div className="lessons-bar">
        <Link href="/dashboard/lessons" className="text-link">
          Retour aux leçons
        </Link>
        <span>Python, niveau {level}</span>
      </div>
      <article className="lesson-reading level-test">
        <h1>
          {level === 3
            ? "Épreuve de fin de parcours"
            : "Test de passage au niveau " + (level + 1)}
        </h1>
        {result.ok ? (
          <LevelTest
            key={session.user.id + level}
            owner={session.user.id}
            initial={await result.json()}
          />
        ) : (
          <p role="alert">
            Impossible de charger le test. Rechargez la page pour retrouver vos
            réponses.
          </p>
        )}
      </article>
    </main>
  );
}
