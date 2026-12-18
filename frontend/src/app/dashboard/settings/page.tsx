import { Moon } from "lucide-react";
import { account } from "@/features/auth/account";
import { darkMode, toggleDarkMode } from "@/features/auth/theme";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { hasPythonLessons } from "@/features/lessons/access";
import { LessonStyleSettings } from "@/features/lessons/style-settings";
import { diagnosticStyle } from "@/features/lessons/styles";

export const metadata = { title: "Paramètres" };
export default async function Settings() {
  const [dark, session, { attempt }] = await Promise.all([
    darkMode(),
    account(),
    loadDiagnostic(),
  ]);
  return (
    <main id="main" className="container dashboard-main">
      <h1>Paramètres</h1>
      <section className="settings-appearance" aria-labelledby="appearance">
        <h2 id="appearance">Apparence</h2>
        <form action={toggleDarkMode} className="settings-row">
          <Moon size={22} aria-hidden="true" />
          <div>
            <strong id="theme-label">Mode sombre</strong>
            <p>Préférence enregistrée dans ce navigateur.</p>
          </div>
          <button
            type="submit"
            role="switch"
            aria-checked={dark}
            aria-labelledby="theme-label"
          >
            <span />
          </button>
        </form>
      </section>
      {session &&
        hasPythonLessons(attempt, session.profile.preferred_language) && (
          <LessonStyleSettings
            diagnostic={diagnosticStyle(attempt?.answers.difficulty)}
            override={session.profile.lesson_style}
            revision={session.profile.revision}
          />
        )}
    </main>
  );
}
