import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { hasPythonLessons } from "@/features/lessons/access";
import { PythonChapter } from "@/features/lessons/python-chapter";
import { loadProgress } from "@/features/lessons/progress";
import { diagnosticStyle } from "@/features/lessons/styles";
import { lessons } from "@/features/lessons/curriculum";
import { redirect } from "next/navigation";
import "@/styles/lessons.css";

export const metadata = { title: "Leçons Python" };

export default async function LessonsPage({
  searchParams,
}: {
  searchParams: Promise<{ lesson?: string | string[] }>;
}) {
  const [session, { attempt }, params] = await Promise.all([
    account(),
    loadDiagnostic(),
    searchParams,
  ]);
  if (
    !session ||
    !hasPythonLessons(attempt, session.profile.preferred_language)
  )
    redirect("/dashboard");

  const index = lessons.findIndex(({ id }) => id === params.lesson);

  const progress = await loadProgress();
  if (!progress)
    return (
      <main className="container lessons-page">
        <h1>Progression indisponible</h1>
        <p>Rechargez la page pour retrouver votre travail.</p>
      </main>
    );
  const firstOpen = lessons.findIndex(
    ({ id }) => !progress.some((row) => row.lesson === id && row.completed),
  );
  if (firstOpen >= 0 && index > firstOpen)
    redirect(`/dashboard/lessons?lesson=${lessons[firstOpen].id}#exercise`);
  return (
    <PythonChapter
      key={`${session.user.id}-${index}`}
      owner={session.user.id}
      index={index}
      progress={progress}
      style={
        session.profile.lesson_style ??
        diagnosticStyle(attempt?.answers.difficulty)
      }
    />
  );
}
