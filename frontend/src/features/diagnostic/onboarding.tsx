"use client";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  Check,
  HardDrive,
  RotateCcw,
} from "lucide-react";
import {
  explanationLabels,
  suggestedExplanation,
} from "@/features/exercises/styles";
import { Brand } from "@/components/brand";
import { languages, languageOrder } from "@/lib/languages";
import { emptyDraft, type Draft, type Answer, answerLabel } from "./storage";
import {
  startDiagnostic,
  saveDiagnostic,
  resetDiagnostic,
  type DiagnosticAttempt,
} from "./actions";
const emptyStatus = "Vos réponses seront enregistrées sur votre compte.";
const savedStatus = "Diagnostic enregistré sur votre compte.";

function isAnswered(answer: Answer | undefined): boolean {
  return answer !== undefined;
}

export function Onboarding({
  initialAttempt,
}: {
  initialAttempt: DiagnosticAttempt | null;
}) {
  const [attempt, setAttempt] = useState(initialAttempt);
  const draft = attempt ?? emptyDraft;
  const [saving, setSaving] = useState(false);
  const [storage, setStorage] = useState(
    initialAttempt ? savedStatus : emptyStatus,
  );
  const [error, setError] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  const focusNext = useRef(false);
  const active = useRef(false);
  const requestId = useRef<{ id: string; language: string } | null>(null);
  useEffect(() => {
    if (focusNext.current && !saving) {
      heading.current?.focus();
      focusNext.current = false;
    }
  }, [draft, saving]);
  async function persist(next: Draft): ReturnType<typeof saveDiagnostic> {
    if (!next.language && attempt)
      return resetDiagnostic(attempt.id, attempt.revision);
    else if (next.language && !attempt) {
      if (requestId.current?.language !== next.language)
        requestId.current = {
          id: crypto.randomUUID(),
          language: next.language,
        };
      return startDiagnostic(next.language, requestId.current.id);
    } else if (attempt)
      return saveDiagnostic(attempt.id, {
        revision: attempt.revision,
        step: next.step,
        review: next.review,
        answers: next.answers,
        complete: next.completed,
      });
    return { attempt: null };
  }
  async function update(next: Draft, focus = true) {
    if (active.current) return;
    active.current = true;
    setSaving(true);
    if (!focus && attempt) setAttempt({ ...attempt, answers: next.answers });
    setError("");
    setStorage("Enregistrement en cours…");
    const result = await persist(next).catch(() => ({
      error: "Enregistrement indisponible. Réessayez dans un instant.",
      attempt: undefined,
    }));
    if (result.error) {
      setAttempt(attempt);
      setError(result.error);
      setStorage("Modification non enregistrée.");
    } else {
      if (!next.language) requestId.current = null;
      setAttempt(result.attempt ?? null);
      setStorage(next.language ? savedStatus : emptyStatus);
      focusNext.current = focus;
    }
    active.current = false;
    setSaving(false);
  }
  const questions = attempt?.questions ?? [];
  const languageLabel = draft.language ? languages[draft.language].label : "";
  const q = questions[draft.step];
  const isSelected = (index: number) => {
    const a = draft.answers[q.id];
    return a === index;
  };
  const count = questions.filter((q) => isAnswered(draft.answers[q.id])).length;
  const scored = questions.filter((q) => q.kind === "technical");
  const finishBeginner =
    draft.step === 5 &&
    count === 6 &&
    attempt?.context_decision === "beginner_exempt";
  const exempt = attempt?.placement_level === 1 && attempt.score === null;
  const correct = attempt?.correct_count ?? 0;
  const corrections = attempt?.corrections ?? {};
  return (
    <>
      <header className="flow-header container">
        <Brand href="/dashboard" />
        <Link href="/dashboard" className="text-link">
          Quitter le diagnostic
        </Link>
      </header>
      <main id="main" className="flow-layout container">
        <aside className="flow-sidebar">
          <p className="flow-title">Votre point de départ.</p>
          <p>Découvrez votre point de départ dans le langage choisi.</p>
          <ol className="chapter-list">
            <li
              className={
                draft.step < 6 && !draft.review && !draft.completed
                  ? "current"
                  : ""
              }
            >
              Votre façon d’apprendre
            </li>
            <li
              className={
                draft.step >= 6 && !draft.review && !draft.completed
                  ? "current"
                  : ""
              }
            >
              Votre diagnostic {languageLabel}
            </li>
            <li className={draft.review || draft.completed ? "current" : ""}>
              Votre récapitulatif
            </li>
          </ol>
          <div className="storage-note">
            <HardDrive size={19} aria-hidden="true" />
            <p role="status">{storage}</p>
          </div>
        </aside>
        <section className="flow-content" inert={saving} aria-busy={saving}>
          {error && (
            <p className="form-error" role="alert">
              {error}
            </p>
          )}
          {!draft.language ? (
            <>
              <h1 ref={heading} tabIndex={-1}>
                Quel langage souhaitez-vous apprendre ?
              </h1>
              <p className="intro">
                Choisissez votre parcours. Après six questions de profil, les
                débutants complets en Python commencent au niveau 1. Les autres
                passent dix questions techniques, chacune sur deux points.
              </p>
              <div className="diagnostic-language-grid">
                {languageOrder.map((language) => (
                  <button
                    type="button"
                    className="button quiet"
                    key={language}
                    onClick={() =>
                      update({ ...emptyDraft, answers: {}, language })
                    }
                  >
                    {languages[language].label}
                  </button>
                ))}
              </div>
            </>
          ) : draft.completed ? (
            <>
              <div className="completion-symbol">
                <Check size={32} aria-hidden="true" />
              </div>
              <h1 ref={heading} tabIndex={-1}>
                Un premier pas,
                <br />
                déjà accompli.
              </h1>
              <p className="intro">
                Vos exercices vous attendent dans votre espace.{" "}
                {attempt?.score != null && (
                  <>
                    Style suggéré pour les corrections :{" "}
                    {explanationLabels[suggestedExplanation(attempt.score)]}.
                    Vous pourrez en choisir un autre.
                  </>
                )}
              </p>
              <div className="summary-line">
                {exempt ? (
                  <>
                    <strong>Niveau 1</strong>
                    <span>
                      Vous débutez en Python. Vous êtes dispensé du test
                      technique.
                    </span>
                  </>
                ) : (
                  <>
                    <strong>{attempt?.score} / 20</strong>
                    <span>
                      Note de votre diagnostic {languageLabel} : {correct}{" "}
                      bonnes réponses sur {scored.length}.{" "}
                      {attempt?.placement_level
                        ? `Niveau de départ : ${attempt.placement_level}.`
                        : "Ce résultat ne certifie pas votre niveau."}
                    </span>
                  </>
                )}
              </div>
              <div className="flow-buttons">
                <Link href="/dashboard" className="button">
                  Retour à mon espace
                </Link>
                {Object.keys(corrections).length > 0 && (
                  <a href="#diagnostic-correction" className="text-link">
                    Voir la correction
                  </a>
                )}
              </div>
              {Object.keys(corrections).length > 0 && (
                <section
                  className="profile-summary"
                  aria-labelledby="diagnostic-correction"
                >
                  <h2 id="diagnostic-correction" tabIndex={-1}>
                    Correction du diagnostic
                  </h2>
                  <ol className="review-list" role="list">
                    {scored.map((question, i) => {
                      const expected = corrections[question.id];
                      if (expected === undefined) return null;
                      const selected = draft.answers[question.id];
                      const matches = selected === expected;
                      return (
                        <li key={question.id}>
                          <div className="min-w-0">
                            <strong>
                              {i + 7}. {question.title}
                            </strong>
                            {question.code && (
                              <pre className="question-code">
                                <code>{question.code}</code>
                              </pre>
                            )}
                            <p>
                              {matches ? "Bonne réponse" : "Réponse incorrecte"}
                            </p>
                            <p>
                              <span>Votre réponse</span>{" "}
                              {answerLabel(question.options, selected)}
                            </p>
                            {!matches && (
                              <p>
                                <span>Réponse attendue</span>{" "}
                                {answerLabel(question.options, expected)}
                              </p>
                            )}
                          </div>
                        </li>
                      );
                    })}
                  </ol>
                </section>
              )}
              <dl className="profile-summary">
                {questions
                  .filter((q) => q.kind === "profile")
                  .map((q) => (
                    <div key={q.id}>
                      <dt>{q.title}</dt>
                      <dd>{answerLabel(q.options, draft.answers[q.id])}</dd>
                    </div>
                  ))}
              </dl>
              <button
                className="text-button reset"
                type="button"
                onClick={() => update({ ...emptyDraft, answers: {} })}
              >
                <RotateCcw size={16} aria-hidden="true" />
                Recommencer le diagnostic
              </button>
            </>
          ) : draft.review ? (
            <>
              <h1 ref={heading} tabIndex={-1}>
                Tout vous ressemble ?
              </h1>
              <p className="intro">
                Relisez vos réponses avant de terminer. Après l’envoi, elles
                seront définitives.
              </p>
              <p className="caption">
                Diagnostic {languageLabel}. Les questions de profil ne sont pas
                notées.
              </p>
              <ol className="review-list">
                {questions.map((q, i) => (
                  <li key={q.id}>
                    <div>
                      <span>
                        {i + 1}. {q.title}
                      </span>
                      <strong>
                        {answerLabel(q.options, draft.answers[q.id])}
                      </strong>
                    </div>
                    <button
                      className="text-button"
                      type="button"
                      aria-label={"Modifier la réponse " + (i + 1)}
                      onClick={() =>
                        update({ ...draft, step: i, review: false })
                      }
                    >
                      Modifier
                    </button>
                  </li>
                ))}
              </ol>
              <div className="flow-buttons">
                <button
                  className="button quiet"
                  type="button"
                  onClick={() =>
                    update({
                      ...draft,
                      review: false,
                      step: questions.length - 1,
                    })
                  }
                >
                  Retour
                </button>
                <button
                  className="button"
                  type="button"
                  onClick={() =>
                    update({ ...draft, completed: true, review: false })
                  }
                >
                  Terminer le diagnostic
                </button>
              </div>
            </>
          ) : (
            <>
              <div className="progress-label">
                <span>
                  Question {draft.step + 1} sur {questions.length}
                </span>
                <span>
                  {count} réponse{count > 1 ? "s" : ""} renseignée
                  {count > 1 ? "s" : ""}
                </span>
              </div>
              <progress
                value={draft.step + 1}
                max={questions.length}
                aria-label="Progression du questionnaire"
              />
              <h1 ref={heading} tabIndex={-1}>
                {q.title}
              </h1>
              <p className="question-helper">
                {draft.step < 6
                  ? "Choisissez la réponse qui vous correspond le mieux."
                  : "Vous découvrez ? « Je ne sais pas encore » est une réponse utile."}
              </p>
              {q.code && (
                <pre className="question-code">
                  <code>{q.code}</code>
                </pre>
              )}
              <fieldset className="answer-options">
                <legend className="sr-only">{q.title}</legend>
                {q.options.map((option, i) => (
                  <label
                    key={option}
                    className={isSelected(i) ? "option selected" : "option"}
                  >
                    <input
                      type="radio"
                      name={q.id}
                      value={i}
                      checked={isSelected(i)}
                      onChange={() => {
                        update(
                          {
                            ...draft,
                            answers: { ...draft.answers, [q.id]: i },
                          },
                          false,
                        );
                      }}
                    />
                    <span>{option}</span>
                    {isSelected(i) && <Check size={18} aria-hidden="true" />}
                  </label>
                ))}
              </fieldset>
              <div className="flow-buttons">
                <button
                  type="button"
                  className="button quiet"
                  disabled={draft.step === 0}
                  onClick={() => update({ ...draft, step: draft.step - 1 })}
                >
                  <ArrowLeft size={17} aria-hidden="true" />
                  Précédent
                </button>
                <button
                  type="button"
                  className="button"
                  onClick={() => {
                    if (!isAnswered(draft.answers[q.id])) {
                      setError("Choisissez une réponse pour continuer.");
                      return;
                    }
                    update({
                      ...draft,
                      completed: finishBeginner,
                      step: finishBeginner
                        ? draft.step
                        : Math.min(questions.length - 1, draft.step + 1),
                      review: draft.step === questions.length - 1,
                    });
                  }}
                >
                  {finishBeginner
                    ? "Commencer au niveau 1"
                    : draft.step === questions.length - 1
                      ? "Vérifier mes réponses"
                      : "Continuer"}
                  <ArrowRight size={17} aria-hidden="true" />
                </button>
              </div>
              <div className="diagnostic-secondary-actions">
                <button
                  type="button"
                  className="text-button"
                  onClick={() => {
                    if (
                      window.confirm(
                        "Changer de langage démarre un nouveau diagnostic. Continuer ?",
                      )
                    )
                      update({ ...emptyDraft, answers: {} });
                  }}
                >
                  Changer de langage
                </button>
                {count === questions.length && (
                  <button
                    className="text-button"
                    type="button"
                    onClick={() => update({ ...draft, review: true })}
                  >
                    Revenir au récapitulatif
                  </button>
                )}
              </div>
            </>
          )}
        </section>
      </main>
    </>
  );
}
