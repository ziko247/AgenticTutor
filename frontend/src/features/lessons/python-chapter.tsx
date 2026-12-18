"use client";
import { useCallback, useState } from "react";
import type { Progress } from "./progress";
import type { LessonStyle } from "./styles";
import { ChapterProgress } from "./chapter-progress";
import { PythonLesson } from "@/features/lessons/python-lesson";
import { inlineCode } from "@/features/lessons/inline-code";

import chapter from "../../../../content/curricula/python/level-1/premiers-programmes.json";
import introduction from "../../../../content/curricula/python/level-1/introduction.json";
import { ArrowLeft, MessageSquare, CircleCheck } from "lucide-react";
import Link from "next/link";
function lessonUrl(id: string) {
  return `/dashboard/lessons?lesson=${id}#lesson-title`;
}

export function PythonChapter({
  owner,
  index,
  progress,
  style,
}: {
  owner: string;
  index: number;
  progress: Progress[];
  style: LessonStyle;
}) {
  const [completed, setCompleted] = useState(
    progress.filter((row) => row.completed).map((row) => row.lesson),
  );
  const lesson = chapter.lessons[index];
  const markComplete = useCallback(
    () =>
      setCompleted((ids) =>
        ids.includes(lesson.id) ? ids : [...ids, lesson.id],
      ),
    [lesson],
  );
  const previous = chapter.lessons[index - 1];
  const next = chapter.lessons[index + 1];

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
            <Link
              href="/dashboard/lessons"
              aria-current={lesson ? undefined : "page"}
            >
              Introduction
            </Link>
            <h3>{chapter.title}</h3>
            <ChapterProgress count={completed.length} />
            <ol>
              {chapter.lessons.map(({ id, title }, i) => (
                <li key={id}>
                  <Link
                    href={lessonUrl(id)}
                    aria-current={index === i ? "page" : undefined}
                  >
                    {title}
                    {completed.includes(id) && (
                      <>
                        <CircleCheck size={17} aria-hidden="true" />
                        <span className="sr-only"> (terminée)</span>
                      </>
                    )}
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

        <article className="lesson-reading" aria-labelledby="lesson-title">
          <header>
            {lesson && (
              <p className="lesson-module-name">
                {chapter.title}, leçon {index + 1} sur {chapter.lessons.length}
              </p>
            )}
            <h2 id="lesson-title" tabIndex={-1}>
              {lesson ? lesson.title : introduction.title}
            </h2>
          </header>
          {lesson ? (
            <PythonLesson
              key={lesson.id}
              lesson={lesson}
              owner={owner}
              style={style}
              initial={progress.find((row) => row.lesson === lesson.id)}
              onComplete={markComplete}
            />
          ) : (
            introduction.sections.map(({ title, text }) => (
              <section key={title}>
                <h3>{title}</h3>
                <p>{text}</p>
              </section>
            ))
          )}
          <section id="next">
            <h3>Suite</h3>
            {lesson && <p>{inlineCode(lesson.next)}</p>}
            <nav
              className="lesson-navigation"
              aria-label="Navigation du chapitre"
            >
              {lesson && (
                <Link
                  className="text-link"
                  href={
                    previous
                      ? lessonUrl(previous.id)
                      : "/dashboard/lessons#lesson-title"
                  }
                >
                  {previous ? "Leçon précédente" : "Revoir l’introduction"}
                </Link>
              )}
              {next ? (
                <Link className="button" href={lessonUrl(next.id)}>
                  {lesson ? "Leçon suivante" : "Commencer la leçon"} «{" "}
                  {next.title} »
                </Link>
              ) : (
                <Link className="button" href="/dashboard">
                  Retour au tableau de bord
                </Link>
              )}
            </nav>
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
