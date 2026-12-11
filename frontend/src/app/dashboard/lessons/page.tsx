import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { hasPythonLessons } from "@/features/lessons/access";
import introduction from "../../../../../content/curricula/python/level-1/introduction.json";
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
            <Link href="/dashboard/lessons" aria-current="page">
              Introduction
            </Link>
          </div>
          <ul className="lessons-upcoming">
            <li>Premiers programmes</li>
            <li>Texte et interaction</li>
            <li>Décisions et répétitions</li>
            <li>Réutiliser son code</li>
            <li>Test de passage</li>
          </ul>
        </nav>

        <article className="lesson-reading" aria-labelledby="lesson-title">
          <header>
            <h2 id="lesson-title">{introduction.title}</h2>
          </header>
          {introduction.sections.map(({ title, text }) => (
            <section key={title}>
              <h3>{title}</h3>
              <p>{text}</p>
            </section>
          ))}
          <section>
            <h3>Suite</h3>
            <p>Le chapitre « Premiers programmes » est en préparation.</p>
          </section>
        </article>

        <aside className="lessons-support" aria-label="Aide à la leçon">
          <section aria-labelledby="lesson-tips">
            <h2 id="lesson-tips">Conseils</h2>
            <p>
              Repérez les données de départ et le résultat attendu avant de
              rédiger vos instructions.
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
