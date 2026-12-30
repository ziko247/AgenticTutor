import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { TutorPanel } from "./tutor-panel";
import type { StructuredLesson } from "./curriculum";
import { inlineCode } from "./inline-code";
import type { LessonStyle } from "./styles";
import { TrainingPanel } from "./training-panel";

export function AdvancedLesson({
  lesson,
  owner,
  style,
  onComplete,
  tutorTarget,
}: {
  lesson: StructuredLesson;
  owner: string;
  tutorTarget: HTMLDivElement | null;
  style: LessonStyle;
  onComplete: () => void;
}) {
  const [status, setStatus] = useState("");
  const [sequence, setSequence] = useState(0);
  useEffect(() => {
    if (status === "passed") onComplete();
  }, [status, onComplete]);
  const { example } = lesson;
  return (
    <>
      {tutorTarget &&
        createPortal(
          status === "active" ? (
            <p>Le tuteur sera disponible après l’épreuve.</p>
          ) : (
            <TutorPanel
              key={sequence}
              owner={owner}
              lesson={lesson.id}
              revision={sequence || 1}
              saved={sequence > 0}
              structured
            />
          ),
          tutorTarget,
        )}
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
          onSequence={setSequence}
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
