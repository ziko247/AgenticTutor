"use client";

import { useState } from "react";
import type chapter from "../../../../content/curricula/python/level-1/premiers-programmes.json";
import type { LessonStyle } from "./styles";
import { checkAnswer, type Feedback } from "./actions";
import { inlineCode } from "./inline-code";

const feedbackLabels = {
  correct: "Réponse correcte",
  partial: "À compléter",
  incorrect: "À corriger",
  unsupported: "Réponse non évaluée",
  error: "Vérification impossible",
};

export function PythonLesson({
  lesson,
  style,
}: {
  lesson: (typeof chapter.lessons)[number];
  style: LessonStyle;
}) {
  const [answer, setAnswer] = useState<number>();
  const [feedback, setFeedback] = useState<Feedback>();
  const [pending, setPending] = useState(false);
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
        <p>{inlineCode(lesson.explanations[style])}</p>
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
        <form
          onSubmit={async (event) => {
            event.preventDefault();
            const code = String(
              new FormData(event.currentTarget).get("code") ?? "",
            );
            setPending(true);
            setFeedback(undefined);
            try {
              setFeedback(await checkAnswer(lesson.id, code));
            } catch {
              setFeedback({
                status: "error",
                message:
                  "Votre réponse est toujours ici. Vérifiez votre connexion et réessayez.",
              });
            } finally {
              setPending(false);
            }
          }}
        >
          <label className="lesson-draft">
            Votre code Python
            <textarea
              name="code"
              maxLength={500}
              readOnly={pending}
              aria-describedby="code-note"
              onChange={() => setFeedback(undefined)}
              rows={3}
              spellCheck={false}
              autoCapitalize="off"
              autoCorrect="off"
            />
          </label>
          <p id="code-note">
            La vérification lit votre code sans l’exécuter ni l’enregistrer.
          </p>
          <button type="submit" className="button" disabled={pending}>
            {pending ? "Vérification…" : "Vérifier mon code"}
          </button>
          <div
            role="status"
            aria-label="Résultat du code"
            className="lesson-feedback"
            data-status={feedback?.status}
          >
            {feedback && (
              <>
                <strong>{feedbackLabels[feedback.status]}</strong>
                <p>{inlineCode(feedback.message)}</p>
              </>
            )}
          </div>
        </form>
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
          aria-label="Réponse à la question"
          data-correct={answer === check.correct}
        >
          {answer !== undefined && inlineCode(check.choices[answer].feedback)}
        </p>
      </section>
    </>
  );
}
