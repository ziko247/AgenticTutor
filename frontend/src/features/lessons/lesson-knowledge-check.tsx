"use client";

import { useState } from "react";
import type { KnowledgeQuestion } from "./python-level-one";

export function LessonKnowledgeCheck({
  question,
}: {
  question: KnowledgeQuestion;
}) {
  const [correct, setCorrect] = useState<boolean | null>(null);

  return (
    <form
      className="lesson-check"
      onSubmit={(event) => {
        event.preventDefault();
        setCorrect(
          new FormData(event.currentTarget).get("output") === question.answer,
        );
      }}
    >
      <fieldset>
        <legend>Que produit ce code ?</legend>
        <pre className="lesson-question-code">
          <code>{question.code}</code>
        </pre>
        <div className="lesson-choices">
          {question.options.map((output) => (
            <label key={output} className="lesson-choice">
              <input
                type="radio"
                name="output"
                value={output}
                required
                onChange={() => setCorrect(null)}
              />
              {output}
            </label>
          ))}
        </div>
      </fieldset>
      <button type="submit" className="button">
        Vérifier ma réponse
      </button>
      <p
        role="status"
        className="lesson-feedback"
        data-correct={correct ?? undefined}
      >
        {correct === true
          ? question.success
          : correct === false
            ? "Réessayez. " + question.hint
            : ""}
      </p>
    </form>
  );
}
