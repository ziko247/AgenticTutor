"use client";

import { useState } from "react";
import type chapter from "../../../../content/curricula/python/level-1/premiers-programmes.json";

const styles = [
  { id: "guided", label: "Pas à pas" },
  { id: "standard", label: "Standard" },
  { id: "concise", label: "En bref" },
] as const;

function inlineCode(text: string) {
  return text
    .split("`")
    .map((part, i) => (i % 2 ? <code key={i}>{part}</code> : part));
}

export function PythonLesson({
  lesson,
  difficulty,
}: {
  lesson: (typeof chapter.lessons)[number];
  difficulty?: number;
}) {
  const [style, setStyle] = useState(styles[difficulty ?? 1] ?? styles[1]);
  const [answer, setAnswer] = useState<number>();
  const { example, exercise, check } = lesson;

  return (
    <>
      <section className="lesson-objective">
        <h3>Objectif et prérequis</h3>
        <p>{lesson.objective}</p>
        <p>{inlineCode(lesson.prerequisite)}</p>
      </section>
      <section>
        <h3>Explication</h3>
        <fieldset className="lesson-styles">
          <legend className="sr-only">Style d’explication</legend>
          {styles.map((option) => (
            <label key={option.id} className="lesson-choice">
              <input
                type="radio"
                name="explanation"
                checked={style.id === option.id}
                onChange={() => setStyle(option)}
              />
              {option.label}
            </label>
          ))}
        </fieldset>
        <p aria-live="polite">{inlineCode(lesson.explanations[style.id])}</p>
      </section>
      <section>
        <h3>Exemple guidé</h3>
        <div className="lesson-code">
          <p>Python</p>
          <pre>
            <code>{example.code}</code>
          </pre>
          <div className="lesson-output">
            <span>Résultat</span>
            <code>{example.output}</code>
          </div>
        </div>
        <p>{inlineCode(example.explanation)}</p>
      </section>
      <section>
        <h3>Exercice</h3>
        <p>{inlineCode(exercise.prompt)}</p>
        <label className="lesson-draft">
          Votre brouillon (sans exécution ni sauvegarde)
          <textarea
            rows={3}
            spellCheck={false}
            autoCapitalize="off"
            autoCorrect="off"
          />
        </label>
        <details className="lesson-disclosure">
          <summary>Voir la correction</summary>
          <pre>
            <code>{exercise.solution}</code>
          </pre>
          <p>{inlineCode(exercise.explanation)}</p>
        </details>
      </section>
      <section className="lesson-check">
        <h3>Vérification</h3>
        <fieldset>
          <legend>{check.question}</legend>
          <pre className="lesson-question-code">
            <code>{check.code}</code>
          </pre>
          <div className="lesson-choices">
            {check.choices.map(({ text }, index) => (
              <label className="lesson-choice" key={text}>
                <input
                  type="radio"
                  name="answer"
                  checked={index === answer}
                  onChange={() => setAnswer(index)}
                />
                <code>{text}</code>
              </label>
            ))}
          </div>
        </fieldset>
        <p
          className="lesson-feedback"
          role="status"
          data-correct={answer === check.correct}
        >
          {answer !== undefined && inlineCode(check.choices[answer].feedback)}
        </p>
      </section>
      <section>
        <h3>Suite</h3>
        <p>{inlineCode(lesson.next)}</p>
      </section>
    </>
  );
}
