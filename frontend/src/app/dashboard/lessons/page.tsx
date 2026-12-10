import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { hasPythonLessons } from "@/features/lessons/access";
import { ArrowLeft, MessageSquare } from "lucide-react";
import Link from "next/link";
import { redirect } from "next/navigation";
import "@/styles/lessons.css";

export const metadata = { title: "Leçons Python" };

export default async function LessonsPage() {
  const [session, { attempt }] = await Promise.all([
    account(),
    loadDiagnostic(),
  ]);
  if (
    !session ||
    !hasPythonLessons(attempt, session.profile.preferred_language)
  )
    redirect("/dashboard");

  return (
    <main id="main" className="container lessons-page">
      <h1 className="sr-only">Leçons Python</h1>
      <div className="lessons-bar">
        <Link href="/dashboard" className="text-link lessons-back">
          <ArrowLeft size={16} aria-hidden="true" />
          Tableau de bord
        </Link>
        <span>Python, niveau 1</span>
      </div>

      <div className="lessons-grid">
        <nav className="lessons-outline" aria-label="Sommaire du niveau">
          <h2>Sommaire du niveau</h2>
          <div className="lessons-module">
            <h3>Premiers programmes</h3>
            <ol>
              <li aria-current="true">Afficher un message</li>
              <li>Donner un nom à une valeur</li>
              <li>Calculer avec des variables</li>
            </ol>
          </div>
          <ul className="lessons-upcoming">
            <li>Texte et interaction</li>
            <li>Décisions et répétitions</li>
            <li>Réutiliser son code</li>
            <li>Test de passage</li>
          </ul>
        </nav>

        <article className="lesson-reading" aria-labelledby="lesson-title">
          <header>
            <p className="lesson-module-name">Premiers programmes</p>
            <h2 id="lesson-title">Afficher un message</h2>
            <p>Écrivez une instruction Python et lisez ce qu’elle affiche.</p>
          </header>

          <section aria-labelledby="lesson-example">
            <h3 id="lesson-example">Exemple guidé</h3>
            <p>
              Placez votre message entre guillemets dans les parenthèses de{" "}
              <code>print()</code>.
            </p>
            <div className="lesson-code">
              <p>Python</p>
              <pre>
                <code>{'print("Bonjour, Python !")'}</code>
              </pre>
              <div className="lesson-output">
                <span>Sortie</span>
                <samp>Bonjour, Python !</samp>
              </div>
            </div>
          </section>
        </article>

        <aside className="lessons-support" aria-label="Aide à la leçon">
          <section aria-labelledby="lesson-tips">
            <h2 id="lesson-tips">Conseils</h2>
            <p>
              Si un message ne s’affiche pas, vérifiez que vous avez fermé les
              guillemets et la parenthèse.
            </p>
          </section>
          <section className="lesson-chat" aria-labelledby="lesson-chat">
            <h2 id="lesson-chat">
              <MessageSquare size={17} aria-hidden="true" />
              Tuteur
            </h2>
            <p>Chat à venir</p>
          </section>
        </aside>
      </div>
    </main>
  );
}
