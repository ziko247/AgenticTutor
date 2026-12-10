"use client";

import { useState } from "react";

export function PrintKnowledgeCheck() {
  const [correct, setCorrect] = useState<boolean | null>(null);

  return (
    <form
      className="lesson-check"
      onSubmit={(event) => {
        event.preventDefault();
        setCorrect(new FormData(event.currentTarget).get("output") === "7");
      }}
    >
      <fieldset>
        <legend>
          Que produit l’instruction <code>print(7)</code> ?
        </legend>
        <div className="lesson-choices">
          {["7", "print(7)", "Rien ne s’affiche"].map((output) => (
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
          ? "Réponse correcte. Le nombre 7 s’affiche."
          : correct === false
            ? "Réessayez. Quelle valeur se trouve dans les parenthèses ?"
            : ""}
      </p>
    </form>
  );
}
