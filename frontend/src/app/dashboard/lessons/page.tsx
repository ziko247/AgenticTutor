import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { hasPythonLessons } from "@/features/lessons/access";
import { LessonKnowledgeCheck } from "@/features/lessons/lesson-knowledge-check";
import {
  firstChapter,
  lessonHref,
  lessonsPath,
} from "@/features/lessons/python-level-one";
import { ArrowLeft, MessageSquare } from "lucide-react";
import Link from "next/link";
import { redirect } from "next/navigation";
import "@/styles/lessons.css";

export const metadata = { title: "Leçons Python" };

export default async function LessonsPage({
  searchParams,
}: {
  searchParams: Promise<{ lesson?: string | string[] }>;
}) {
  const [session, { attempt }, { lesson: requested }] = await Promise.all([
    account(),
    loadDiagnostic(),
    searchParams,
  ]);
  if (
    !session ||
    !hasPythonLessons(attempt, session.profile.preferred_language)
  )
    redirect("/dashboard");

  const index =
    requested === undefined
      ? 0
      : firstChapter.findIndex(({ id }) => id === requested);
  if (index < 0) redirect(lessonsPath);
  const lesson = firstChapter[index];
  const next = firstChapter[index + 1];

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
              {firstChapter.map((item) => (
                <li key={item.id}>
                  <Link
                    href={lessonHref(item)}
                    aria-current={item.id === lesson.id ? "page" : undefined}
                  >
                    {item.title}
                  </Link>
                </li>
              ))}
            </ol>
          </div>
          <ul className="lessons-upcoming">
            <li>Texte et interaction</li>
            <li>Décisions et répétitions</li>
            <li>Réutiliser son code</li>
            <li>Test de passage</li>
          </ul>
        </nav>

        <article
          key={lesson.id}
          className="lesson-reading"
          aria-labelledby="lesson-title"
        >
          <header>
            <p className="lesson-module-name">Premiers programmes</p>
            <h2 id="lesson-title">{lesson.title}</h2>
          </header>

          <section
            className="lesson-objective"
            aria-labelledby="lesson-objective"
          >
            <h3 id="lesson-objective">Objectif et prérequis</h3>
            <p>{lesson.objective}</p>
          </section>

          <section aria-labelledby="lesson-explanation">
            <h3 id="lesson-explanation">Explication</h3>
            <p>{lesson.explanation}</p>
          </section>

          <section aria-labelledby="lesson-example">
            <h3 id="lesson-example">Exemple guidé</h3>
            <div className="lesson-code">
              <p>Python</p>
              <pre>
                <code>{lesson.example}</code>
              </pre>
              <div className="lesson-output">
                <span>Sortie</span>
                <samp>{lesson.output}</samp>
              </div>
            </div>
            <p>{lesson.takeaway}</p>
          </section>

          <section aria-labelledby="lesson-exercise">
            <h3 id="lesson-exercise">Exercice</h3>
            <p>{lesson.exercise}</p>
            <label className="lesson-draft">
              Votre instruction Python
              <textarea
                rows={lesson.solution.split("\n").length + 1}
                autoCapitalize="off"
                spellCheck={false}
              />
            </label>
            <details className="lesson-disclosure">
              <summary>Voir un indice</summary>
              <p>{lesson.hint}</p>
            </details>
            <details className="lesson-disclosure">
              <summary>Afficher la correction</summary>
              <pre>
                <code>{lesson.solution}</code>
              </pre>
            </details>
          </section>

          <section aria-labelledby="lesson-verification">
            <h3 id="lesson-verification">Vérification</h3>
            <LessonKnowledgeCheck question={lesson.question} />
          </section>

          <section aria-labelledby="lesson-next">
            <h3 id="lesson-next">Suite</h3>
            {next ? (
              <Link className="text-link" href={lessonHref(next)}>
                {next.title}
              </Link>
            ) : (
              <p>
                Le prochain chapitre, Texte et interaction, sera disponible plus
                tard.
              </p>
            )}
          </section>
        </article>

        <aside className="lessons-support" aria-label="Aide à la leçon">
          <section aria-labelledby="lesson-tips">
            <h2 id="lesson-tips">Conseils</h2>
            {lesson.tips.map((tip) => (
              <p key={tip}>{tip}</p>
            ))}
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
