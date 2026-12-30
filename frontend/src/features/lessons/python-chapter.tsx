"use client";
import { useCallback, useState } from "react";
import type { Progress } from "./progress";
import type { LessonStyle } from "./styles";
import { ChapterProgress } from "./chapter-progress";
import { TutorPanel } from "./tutor-panel";
import { PythonLesson } from "@/features/lessons/python-lesson";
import { inlineCode } from "@/features/lessons/inline-code";

import { AdvancedLesson } from "./advanced-lesson";
import {
  chapters as basicChapters,
  lessons as basics,
  courseFor,
} from "./curriculum";
import introduction from "../../../../content/curricula/python/level-1/introduction.json";
import {
  ArrowLeft,
  MessageSquare,
  CircleCheck,
  LockKeyhole,
} from "lucide-react";
import Link from "next/link";
function lessonUrl(id: string) {
  return `/dashboard/lessons?lesson=${id}#lesson-title`;
}

export function PythonChapter({
  owner,
  index,
  level,
  progress,
  style,
}: {
  owner: string;
  index: number;
  level: number;
  progress: (Progress | Pick<Progress, "lesson" | "completed">)[];
  style: LessonStyle;
}) {
  const advanced = level > 1;
  const { chapters, lessons } = advanced
    ? courseFor(level)
    : { chapters: basicChapters, lessons: basics };
  const [completed, setCompleted] = useState(
    progress.filter((row) => row.completed).map((row) => row.lesson),
  );
  const lesson = lessons[index];
  const [tutorTarget, setTutorTarget] = useState<HTMLDivElement | null>(null);
  const active = chapters.find((c) => c.title === lesson?.chapter);
  const markComplete = useCallback(() => {
    const id =
      level === 1 ? basics[index].id : courseFor(level).lessons[index].id;
    setCompleted((ids) => (ids.includes(id) ? ids : [...ids, id]));
  }, [index, level]);
  const previous = lessons[index - 1];
  const next = lessons[index + 1];
  const firstOpen = lessons.findIndex(({ id }) => !completed.includes(id));
  const locked = (id: string) =>
    firstOpen >= 0 && lessons.findIndex((l) => l.id === id) > firstOpen;

  return (
    <main id="main" className="container lessons-page">
      <h1 className="sr-only">Leçons Python</h1>
      <div className="lessons-bar">
        <Link href="/dashboard" className="text-link lessons-back">
          <ArrowLeft size={16} aria-hidden="true" />
          Tableau de bord
        </Link>
        <span>Python, niveau {level}</span>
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
            {chapters.map((chapter, i) => (
              <div
                key={chapter.title}
                className="lesson-chapter"
                aria-label={chapter.title}
                role="group"
              >
                <h3>
                  {i + 1}. {chapter.title}
                </h3>
                <ChapterProgress chapter={chapter} completed={completed} />
                <ol>
                  {chapter.lessons.map(({ id, title }) => (
                    <li key={id}>
                      {locked(id) ? (
                        <span className="lesson-locked">
                          <LockKeyhole size={15} aria-hidden="true" />
                          {title}
                          <span className="sr-only"> (verrouillée)</span>
                        </span>
                      ) : (
                        <Link
                          prefetch={false}
                          href={lessonUrl(id)}
                          aria-current={lesson?.id === id ? "page" : undefined}
                        >
                          {title}
                          {completed.includes(id) && (
                            <>
                              <CircleCheck size={17} aria-hidden="true" />
                              <span className="sr-only"> (terminée)</span>
                            </>
                          )}
                        </Link>
                      )}
                    </li>
                  ))}
                </ol>
              </div>
            ))}
          </div>
          <Link
            className="level-test-link"
            prefetch={false}
            href="/dashboard/lessons/level-test"
          >
            {firstOpen >= 0 && <LockKeyhole size={15} aria-hidden="true" />}
            {level === 3 ? "Épreuve de fin de parcours" : "Test de passage"}
          </Link>
        </nav>

        <article className="lesson-reading" aria-labelledby="lesson-title">
          <header>
            {lesson && (
              <p className="lesson-module-name">
                {lesson.chapter}, leçon {lesson.index + 1} sur{" "}
                {active?.lessons.length}
              </p>
            )}
            <h2 id="lesson-title" tabIndex={-1}>
              {lesson
                ? lesson.title
                : advanced
                  ? level === 2
                    ? "Décider, répéter et organiser les données"
                    : "Écrire des programmes modulaires"
                  : introduction.title}
            </h2>
          </header>
          {lesson ? (
            "tip" in lesson ? (
              <AdvancedLesson
                tutorTarget={tutorTarget}
                key={lesson.id}
                lesson={lesson}
                owner={owner}
                style={style}
                onComplete={markComplete}
              />
            ) : (
              <PythonLesson
                key={lesson.id}
                lesson={lesson}
                owner={owner}
                tutorTarget={tutorTarget}
                style={style}
                initial={progress.find(
                  (row): row is Progress =>
                    "code" in row && row.lesson === lesson.id,
                )}
                onComplete={markComplete}
              />
            )
          ) : level === 2 ? (
            <section>
              <h3>Votre parcours</h3>
              <p>
                Vous allez décider si une inscription est possible, répéter un
                calcul puis organiser des notes dans une liste ou un
                dictionnaire.
              </p>
              <p>
                Commencez par une question concrète. Une salle de 30 places
                peut-elle accueillir une personne de plus si 30 personnes sont
                déjà inscrites ?
              </p>
            </section>
          ) : advanced ? (
            <section>
              <h3>Votre parcours</h3>
              <p>
                Vous allez écrire des fonctions, créer des objets et traiter les
                erreurs dans un programme qui manipule des fichiers. Les neuf
                leçons supposent que vous connaissez déjà les conditions et les
                boucles.
              </p>
              <p>
                Le premier chapitre commence par un calcul de tarif. À chaque
                appel, quels arguments la fonction reçoit-elle ?
              </p>
            </section>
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
              aria-label="Navigation des leçons"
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
              {next && locked(next.id) ? (
                <p>Terminez cette leçon pour débloquer « {next.title} ».</p>
              ) : next ? (
                <Link
                  prefetch={false}
                  className="button"
                  href={lessonUrl(next.id)}
                >
                  {!lesson
                    ? "Commencer la leçon"
                    : next.chapter === lesson.chapter
                      ? "Leçon suivante"
                      : "Chapitre suivant · " + next.chapter}{" "}
                  « {next.title} »
                </Link>
              ) : (
                <Link
                  className="button"
                  prefetch={false}
                  href={
                    firstOpen < 0
                      ? "/dashboard/lessons/level-test"
                      : "/dashboard"
                  }
                >
                  {firstOpen < 0
                    ? level === 3
                      ? "Épreuve de fin de parcours"
                      : "Test de passage"
                    : "Retour au tableau de bord"}
                </Link>
              )}
              {!next && firstOpen < 0 && (
                <Link href="/dashboard" className="text-link">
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
          {advanced && !lesson ? (
            <section>
              <h2>Validation</h2>
              <p>
                Terminez au moins huit exercices dans trois formats différents.
                L’épreuve s’ouvre dès que vos réponses montrent une maîtrise
                suffisante. Il faut au moins 4 bonnes réponses sur 5 pour
                continuer.
              </p>
            </section>
          ) : (
            <section className="lesson-chat" aria-labelledby="lesson-chat">
              <h2 id="lesson-chat">
                <MessageSquare size={17} aria-hidden="true" />
                Tuteur
              </h2>
              {lesson ? (
                <div ref={setTutorTarget} />
              ) : (
                <TutorPanel
                  owner={owner}
                  lesson="introduction"
                  revision={1}
                  saved
                />
              )}
            </section>
          )}
        </aside>
      </div>
    </main>
  );
}
