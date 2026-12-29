"use client";

import { useLessonProgress } from "./use-lesson-progress";
import { lessons, type Lesson } from "./curriculum";
import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { PracticePanel } from "./practice-panel";
import { TrainingPanel } from "./training-panel";
import { TutorPanel } from "./tutor-panel";
import type { LessonStyle } from "./styles";
import type { Progress, Step } from "./progress";
import { inlineCode } from "./inline-code";

const feedbackLabels = {
  correct: "Réponse correcte",
  partial: "À compléter",
  incorrect: "À corriger",
  unsupported: "Réponse non évaluée",
};

function GuidedExample({ lesson }: { lesson: Lesson }) {
  const { example } = lesson;
  const [value, setValue] = useState(
    "input" in example ? example.input : undefined,
  );
  let output = example.output;
  if (value !== undefined) {
    if (lesson.id === "input") output = "Cap sur " + value;
    else
      output = /^[+-]?[0-9]+$/.test(value.trim())
        ? String(BigInt(value.trim()) + BigInt(1))
        : "ValueError · La saisie doit représenter un entier.";
  }
  return (
    <div className="lesson-code">
      <p>Python</p>
      <pre>
        <code>{example.code}</code>
      </pre>
      {value !== undefined && (
        <label className="lesson-demo">
          {lesson.id === "input"
            ? "Ville à essayer"
            : "Nombre de voyageurs à essayer"}
          <input
            value={value}
            maxLength={40}
            autoComplete="off"
            onChange={(event) => setValue(event.target.value)}
          />
        </label>
      )}
      <div className="lesson-output">
        <span>{value !== undefined ? "Résultat simulé" : "Résultat"}</span>
        <code aria-live="polite">{output}</code>
      </div>
    </div>
  );
}

function SuggestedStep({ step }: { step: Step }) {
  const [hidden, setHidden] = useState(false);
  // Review and transfer already have an interactive prompt in PracticePanel.
  if (hidden || step.action === "review" || step.action === "transfer")
    return null;
  const target = lessons.find(({ id }) => id === step.target);
  if (!target) return null;
  const [href, label] = {
    hint: ["#lesson-chat", "Demander un indice au tuteur"],
    example: ["#lesson-chat", "Demander un exemple au tuteur"],
    clarify: ["#exercise", "Relire la consigne"],
    prerequisite: [
      `/dashboard/lessons?lesson=${target.id}#explanation`,
      `Revoir « ${target.title} »`,
    ],
    retry: ["#lesson-code", "Reprendre mon code"],
    quiz: ["#quiz", "Passer à la vérification"],
    revisit: ["#example", "Revoir l’exemple guidé"],
    advance: ["/dashboard#mastery", "Consulter la suite du parcours"],
  }[step.action];
  return (
    <aside className="lesson-step" aria-label="Étape proposée">
      <p>{step.explanation}</p>
      <div>
        <a href={href} className="text-link">
          {label}
        </a>
        <button
          type="button"
          aria-label="Masquer la suggestion"
          onClick={() => setHidden(true)}
        >
          Masquer
        </button>
      </div>
    </aside>
  );
}

export function PythonLesson({
  lesson,
  style,
  owner,
  tutorTarget,
  initial,
  onComplete,
}: {
  lesson: Lesson;
  style: LessonStyle;
  owner: string;
  tutorTarget: HTMLDivElement | null;
  initial?: Progress;
  onComplete: () => void;
}) {
  const {
    editor,
    mastery,
    setMastery,
    practice,
    setPractice,
    step,
    setStep,
    openSolution,
    revision,
    answer,
    feedback,
    completed,
    state,
    save,
    edit,
    move,
    choose,
    check: verify,
  } = useLessonProgress(owner, lesson.id, initial, onComplete);
  const [examStatus, setExamStatus] = useState<string>("");
  const inExam = examStatus === "active";
  useEffect(() => {
    if (examStatus === "passed") onComplete();
  }, [examStatus, onComplete]);
  const { example, exercise, check } = lesson;
  const [attempt, setAttempt] = useState(0);

  return (
    <>
      {tutorTarget &&
        inExam &&
        createPortal(
          <p>Le tuteur sera disponible à la fin de l’épreuve.</p>,
          tutorTarget,
        )}
      {tutorTarget &&
        !inExam &&
        createPortal(
          <TutorPanel
            key={attempt}
            lesson={lesson.id}
            onPractice={(task, next) => {
              setPractice(task);
              setStep(next);
            }}
            owner={owner}
            revision={revision}
            saved={state === "saved"}
            feedback={feedback}
          />,
          tutorTarget,
        )}
      <section className="lesson-objective">
        <h3>Objectif et prérequis</h3>
        <p>{lesson.objective}</p>
        <p>{inlineCode(lesson.prerequisite)}</p>
      </section>
      <section id="explanation">
        <h3>Explication</h3>
        <p>{inlineCode(lesson.explanations[style])}</p>
      </section>
      <section id="example">
        <h3>Exemple guidé</h3>
        <GuidedExample lesson={lesson} />
        <p>{inlineCode(example.explanation)}</p>
      </section>
      <section id="exercise">
        <TrainingPanel
          key={owner}
          owner={owner}
          lesson={lesson.id}
          onStatus={setExamStatus}
        />
        <div hidden={inExam}>
          <h3 id="lesson-validation">Exercice libre avec le tuteur</h3>
          <p>
            Utilisez cet exercice et la vérification libre pour réviser. Seule
            l’épreuve de cinq questions valide la leçon.
          </p>
          <p>{inlineCode(exercise.prompt)}</p>
          <form
            onSubmit={(event) => {
              event.preventDefault();
              setAttempt((n) => n + 1);
              verify();
            }}
          >
            <label className="lesson-draft">
              Votre code Python
              <textarea
                id="lesson-code"
                name="code"
                maxLength={500}
                ref={editor}
                defaultValue={initial?.code}
                onSelect={(event) => move(event.currentTarget)}
                aria-describedby="code-note"
                onChange={(event) => {
                  setAttempt((n) => n + 1);
                  edit(event.currentTarget);
                }}
                rows={3}
                spellCheck={false}
                autoCapitalize="off"
                autoCorrect="off"
              />
            </label>
            <p id="code-note">
              Le correcteur lit le code sans l’exécuter. Votre brouillon se
              sauvegarde automatiquement.
            </p>
            <button type="submit" className="button">
              Vérifier mon code
            </button>

            <a className="text-link tutor-jump" href="#lesson-chat">
              Demander de l’aide
            </a>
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
          <div aria-live="polite">
            {practice && practice.mode !== "example" && (
              <PracticePanel
                key={practice.item ?? practice.mode}
                task={practice}
                lesson={lesson.id}
                owner={owner}
                revision={revision}
                saved={state === "saved"}
                onChange={(task, skill, next) => {
                  setPractice(task);
                  setStep(next);
                  setMastery(skill);
                }}
              />
            )}
            {step && (
              <SuggestedStep
                key={`${step.reason}-${step.target}-${attempt}`}
                step={step}
              />
            )}
          </div>
          <details
            className="lesson-disclosure"
            onToggle={(e) => {
              if (e.currentTarget.open) openSolution();
            }}
          >
            <summary>Voir la correction</summary>
            <pre>
              <code>{exercise.solution}</code>
            </pre>
            <p>{inlineCode(exercise.explanation)}</p>
          </details>
        </div>
      </section>
      <section id="quiz" className="lesson-check" hidden={inExam}>
        <h3>Vérification libre</h3>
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
                  onChange={() => choose(index)}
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
          {answer !== null && inlineCode(check.choices[answer].feedback)}
        </p>
        <div className="lesson-save" role="status">
          {(completed || examStatus === "passed") && (
            <strong>Leçon terminée</strong>
          )}
          {state === "conflict" ? (
            <p>
              Une autre version existe. Copiez votre code avant de recharger la
              page.
            </p>
          ) : state === "error" ? (
            <p>
              Échec de l’enregistrement.{" "}
              <button className="text-button" onClick={() => void save()}>
                Réessayer
              </button>
            </p>
          ) : state === "saving" ? (
            "Enregistrement…"
          ) : (
            "Enregistré sur votre compte."
          )}
        </div>
        {mastery && (mastery.observations > 0 || mastery.assisted > 0) && (
          <p className="lesson-estimate" aria-live="polite">
            {mastery.estimate === null ? (
              "Exercice réalisé avec aide. Essayez un nouveau cas sans indice."
            ) : (
              <>
                Maîtrise estimée à <strong>{mastery.estimate} %</strong> sur{" "}
                {mastery.observations}{" "}
                {mastery.observations === 1
                  ? "question distincte"
                  : "questions distinctes"}
                .
              </>
            )}{" "}
            <a className="text-link" href="/dashboard#mastery">
              Voir mon bilan
            </a>
          </p>
        )}
      </section>
    </>
  );
}
