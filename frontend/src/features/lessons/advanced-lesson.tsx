import { useEffect, useState } from "react";
import type { StructuredLesson } from "./curriculum";
import { inlineCode } from "./inline-code";
import type { LessonStyle } from "./styles";
import { TrainingPanel } from "./training-panel";

export function AdvancedLesson({
  lesson,
  owner,
  style,
  onComplete,
}: {
  lesson: StructuredLesson;
  owner: string;
  style: LessonStyle;
  onComplete: () => void;
}) {
  const [status, setStatus] = useState("");
  useEffect(() => {
    if (status === "passed") onComplete();
  }, [status, onComplete]);
  const { example } = lesson;
  return (
    <>
      <section className="lesson-objective">
        <h3>Objectif et prérequis</h3>
        <p>{inlineCode(lesson.objective)}</p>
        <p>
          <strong>Prérequis</strong> · {inlineCode(lesson.prerequisite)}
        </p>
      </section>
      <section id="explanation">
        <h3>Explication</h3>
        <p>{inlineCode(lesson.explanations[style])}</p>
      </section>
      <section id="example">
        <h3>Exemple guidé</h3>
        <pre className="lesson-question-code">
          <code>{example.code}</code>
        </pre>
        <details className="lesson-disclosure">
          <summary>Voir le résultat et le raisonnement</summary>
          <pre>
            <code>{example.output}</code>
          </pre>
          <p>{inlineCode(example.explanation)}</p>
        </details>
        <p>{inlineCode(lesson.tip)}</p>
      </section>
      <section id="exercise">
        <p>
          Pour les réponses en code, gardez la structure du modèle. Le
          correcteur compare les instructions sans exécuter votre programme.
        </p>
        <TrainingPanel
          advanced
          owner={owner}
          lesson={lesson.id}
          onStatus={setStatus}
        />
      </section>
      <section id="quiz">
        <h3>Vérification</h3>
        <p>
          {status === "passed"
            ? "Leçon terminée. Vous pouvez revoir les exemples et poursuivre votre parcours."
            : status === "active"
              ? "Épreuve en cours. Chaque réponse est définitive."
              : "L’épreuve de cinq questions se déroule dans le panneau d’entraînement. Vous pouvez la reprendre là où vous vous êtes arrêté."}
        </p>
      </section>
    </>
  );
}
