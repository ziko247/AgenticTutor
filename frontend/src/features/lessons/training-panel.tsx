"use client";

import { useEffect, useRef, useState } from "react";
import { inlineCode } from "./inline-code";

const formats = {
  quiz: "QCM",
  read: "Lecture de code",
  complete: "Compléter le code",
  debug: "Corriger une erreur",
  write: "Écrire une instruction",
  scenario: "Mise en situation",
};
const levels = { easy: "Facile", medium: "Intermédiaire", hard: "Difficile" };
type Item = {
  id: string;
  format: keyof typeof formats;
  difficulty: keyof typeof levels;
  prompt: string;
  starter: string | null;
  options: string[] | null;
  tries: number;
  previous: string | number | null;
  done: boolean;
  correct: boolean | null;
  hints: string[];
  solution?: string;
  explanation?: string;
};
type Session = {
  version: number;
  sequence: number;
  completed: number;
  solved: number;
  first_count: number;
  first_correct: number;
  has_next: boolean;
  exam: {
    status: "locked" | "ready" | "active" | "review" | "passed";
    series: number;
    position?: number;
    question?: Pick<Item, "id" | "format" | "prompt" | "starter" | "options">;
    score?: number;
    topics?: string[];
  };
  wait: number;
  plan: {
    minimum: number;
    formats: number;
    min_formats: number;
    message: string;
    ready: boolean;
    estimate: number | null;
    review: boolean;
    reason: string;
  };
  item: Item | null;
  unsupported?: boolean;
};

async function request(
  owner: string,
  lesson: string,
  submission?: object | number,
  signal?: AbortSignal,
): Promise<Session> {
  const response = await fetch("/dashboard/lessons/training", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Lesson-Owner": owner },
    body: JSON.stringify(
      typeof submission === "number"
        ? { lesson, start: submission }
        : { lesson, submission },
    ),
    signal,
  });
  if (response.status === 409)
    throw new Error(
      "Cette série a changé. Actualisez pour retrouver votre dernier essai.",
    );
  if (!response.ok)
    throw new Error(
      "Entraînement indisponible. Actualisez avant de renvoyer votre réponse.",
    );
  return response.json();
}

function Timer({ seconds, resume }: { seconds: number; resume: () => void }) {
  const [left, setLeft] = useState(seconds);
  useEffect(() => {
    const end = Date.now() + seconds * 1000;
    const timer = window.setInterval(() => {
      const remaining = Math.max(0, Math.ceil((end - Date.now()) / 1000));
      setLeft(remaining);
      if (!remaining) window.clearInterval(timer);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [seconds]);
  if (!left)
    return (
      <p>
        Le délai du QCM est écoulé.{" "}
        <button type="button" className="text-button" onClick={resume}>
          Reprendre la série
        </button>
      </p>
    );
  return (
    <p>
      QCM en pause pendant{" "}
      <strong role="timer">
        {Math.floor(left / 60)} min {left % 60} s
      </strong>
      . Vous pouvez travailler les autres formats.
    </p>
  );
}

export function TrainingPanel({
  owner,
  lesson,
  advanced = false,
  onStatus,
  onSequence,
}: {
  owner: string;
  lesson: string;
  advanced?: boolean;
  onStatus: (status: Session["exam"]["status"]) => void;
  onSequence?: (sequence: number) => void;
}) {
  const [session, setSession] = useState<Session | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [answer, setAnswer] = useState<string | number>("");
  const title = useRef<HTMLHeadingElement>(null);
  const exam = session?.exam;
  const active = exam?.status === "active";
  const item: Item | null | undefined = exam?.question
    ? {
        ...exam.question,
        difficulty: "easy",
        tries: 0,
        previous: null,
        done: false,
        correct: null,
        hints: [],
      }
    : session?.item;
  const program =
    advanced &&
    item?.starter &&
    ["write", "debug", "scenario"].includes(item.format)
      ? item.starter
      : null;
  useEffect(() => {
    if (exam) onStatus(exam.status);
    if (session) onSequence?.(session.sequence);
  }, [exam, onStatus, onSequence, session]);
  function display(data: Session) {
    setSession(data);
    if (!data.unsupported) setAnswer(data.item?.previous ?? "");
  }
  useEffect(() => {
    const controller = new AbortController();
    request(owner, lesson, undefined, controller.signal)
      .then(display)
      .catch(() => {
        if (!controller.signal.aborted)
          setError("Impossible de charger votre entraînement.");
      });
    return () => controller.abort();
  }, [owner, lesson]);
  async function send(submit = false, start = false) {
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      const data = await request(
        owner,
        lesson,
        start
          ? session?.sequence
          : submit && item && session
            ? {
                version: session.version,
                sequence: session.sequence,
                item: item.id,
                answer,
              }
            : undefined,
      );
      display(data);
      if (!submit || active) title.current?.focus();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Enregistrement impossible.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <div
      className="print-training"
      role="region"
      aria-labelledby="training-title"
    >
      <h3 id="training-title" ref={title} tabIndex={-1}>
        {active ? "Épreuve de validation" : "Entraînement guidé"}
      </h3>
      {active ? (
        <p>
          Question {exam.position} sur 5 · Une réponse par question, sans
          indice. Chaque réponse est enregistrée. La note apparaît à la fin.
        </p>
      ) : (
        <p>
          Vous avez trois essais par question. Vos réponses sont enregistrées et
          déterminent la suite de votre entraînement. Pour valider cette leçon,
          réussissez au moins 4 questions sur 5 à l’épreuve finale.
        </p>
      )}
      {!session && !error && <p role="status">Chargement de votre série…</p>}
      {session && !active && (
        <>
          <p className="training-count">
            {session.completed}{" "}
            {session.completed === 1
              ? "exercice terminé"
              : "exercices terminés"}{" "}
            (minimum {session.plan.minimum}) · {session.plan.formats}{" "}
            {session.plan.formats === 1 ? "format" : "formats"} (minimum{" "}
            {session.plan.min_formats})
          </p>
          <progress
            className="training-progress"
            aria-label="Minimum d’exercices terminés"
            value={Math.min(session.completed, session.plan.minimum)}
            max={session.plan.minimum}
          />
          <p>
            {session.solved} {session.solved === 1 ? "réussite" : "réussites"} ·{" "}
            {session.completed - session.solved} avec correction
          </p>
          {session.first_count > 0 && (
            <p>
              Réussite au premier essai ·{" "}
              <strong>
                {session.first_correct}/{session.first_count} (
                {Math.round(
                  (100 * session.first_correct) / session.first_count,
                )}{" "}
                %)
              </strong>{" "}
              · Maîtrise estimée de {session.plan.estimate} % en entraînement
            </p>
          )}
          {exam?.score !== undefined && (
            <div className="exam-result" role="status">
              <strong>
                {exam.status === "passed"
                  ? "Épreuve réussie"
                  : "Épreuve à reprendre"}{" "}
                · {exam.score}/5 ({exam.score * 20} %)
              </strong>
              {!!exam.topics?.length && (
                <p>Points à revoir · {exam.topics.join(", ")}.</p>
              )}
              {exam.status === "review" && (
                <p>
                  Réussissez deux nouveaux exercices de suite au premier essai
                  et retrouvez les critères de maîtrise avant la prochaine
                  série.
                </p>
              )}
              {exam.status === "passed" && (
                <p>
                  {lesson === "comprehension"
                    ? "Vous avez terminé les neuf leçons du niveau 2."
                    : lesson === "modules"
                      ? "Vous avez terminé les neuf leçons du niveau 3."
                      : lesson === "conversion"
                        ? "Vous avez terminé les six leçons du niveau 1."
                        : "La leçon suivante est débloquée."}{" "}
                  <a className="text-link" href="#next">
                    Aller à la suite
                  </a>
                </p>
              )}
            </div>
          )}
          {session.plan.ready && (
            <div className="exam-result">
              <p>
                Vous pouvez passer l’épreuve. Chaque réponse est définitive.
                Vous pourrez reprendre après une interruption.
              </p>
              <button
                type="button"
                className="button"
                disabled={busy}
                onClick={() => void send(false, true)}
              >
                Commencer l’épreuve
              </button>
            </div>
          )}
          {!item?.done && <Guidance session={session} />}
          {session.wait > 0 && (
            <Timer
              key={session.wait}
              seconds={session.wait}
              resume={() => void send()}
            />
          )}
        </>
      )}
      {item && (
        <>
          <h4>
            {lesson !== "print" && item.format === "write"
              ? "Écrire un programme"
              : formats[item.format]}
            {!active && ` · ${levels[item.difficulty]}`}
          </h4>
          <form
            onSubmit={(event) => {
              event.preventDefault();
              if (!item.done && !error) void send(true);
            }}
          >
            <fieldset disabled={busy || item.done || !!error}>
              <legend>{inlineCode(item.prompt)}</legend>
              {item.starter && (
                <pre className="lesson-question-code">
                  <code>{item.starter}</code>
                </pre>
              )}
              {program && !item.done && !answer && (
                <button
                  type="button"
                  className="text-button"
                  onClick={() => setAnswer(program)}
                >
                  Utiliser le modèle
                </button>
              )}
              {item.options ? (
                <div className="lesson-choices">
                  {item.options.map((option, i) => (
                    <label className="lesson-choice" key={option}>
                      <input
                        type="radio"
                        name="training-answer"
                        checked={answer === i}
                        onChange={() => setAnswer(i)}
                      />
                      <code>{option}</code>
                    </label>
                  ))}
                </div>
              ) : (
                <label className="lesson-draft">
                  {item.format === "read"
                    ? "Sortie attendue"
                    : item.format === "complete"
                      ? "Partie manquante"
                      : lesson === "print"
                        ? "Votre instruction"
                        : "Votre programme"}
                  <textarea
                    rows={
                      program
                        ? program.split("\n").length + 1
                        : lesson === "print"
                          ? 2
                          : 3
                    }
                    autoCapitalize="off"
                    spellCheck={false}
                    autoCorrect="off"
                    value={answer}
                    maxLength={500}
                    onChange={(e) => setAnswer(e.target.value)}
                  />
                </label>
              )}
              {!item.done && (
                <button
                  className="button"
                  type="submit"
                  disabled={typeof answer === "string" && !answer.trim()}
                >
                  {busy
                    ? "Vérification…"
                    : active
                      ? "Enregistrer ma réponse"
                      : "Vérifier ma réponse"}
                </button>
              )}
            </fieldset>
          </form>
          <div
            role="status"
            aria-label="Retour sur l’entraînement"
            className="lesson-feedback"
            data-status={item.correct ? "correct" : undefined}
          >
            {session?.unsupported && active && (
              <p>
                Réponse non évaluable. Reformulez votre réponse à cette
                question.
              </p>
            )}
            {session?.unsupported && !active && (
              <p>
                Réponse hors grille. Aucun essai décompté.{" "}
                {item.format === "complete"
                  ? "Écrivez uniquement ce qui manque à la place de ___."
                  : lesson === "print"
                    ? "Utilisez une seule instruction print avec un texte entre guillemets."
                    : advanced
                      ? "Conservez la structure du modèle et modifiez seulement la partie demandée."
                      : "Utilisez les affectations demandées, puis une ligne avec print."}
              </p>
            )}
            {active ? null : item.done ? (
              <>
                <strong>
                  {item.correct
                    ? "Bonne réponse !"
                    : "Trois essais utilisés. Voici une correction."}
                </strong>
                <pre>
                  <code>{item.solution}</code>
                </pre>
                <p>{item.explanation}</p>
                {!item.correct && item.format === "quiz" && (
                  <p>
                    Après la pause, vous pourrez reprendre cette notion sur un
                    autre exemple s’il en reste un.
                  </p>
                )}
              </>
            ) : (
              <>
                {item.tries > 0 && (
                  <strong>À corriger. Réessayez sur la même question.</strong>
                )}
                <p>
                  {3 - item.tries}{" "}
                  {item.tries === 2 ? "essai restant" : "essais restants"}
                </p>
                {item.hints.map((hint, i) => (
                  <p key={hint}>
                    <strong>Indice {i + 1}.</strong> {hint}
                  </p>
                ))}
              </>
            )}
          </div>
          {item.done && session && <Guidance session={session} />}
          {item.done &&
            session &&
            session.has_next &&
            session.plan.reason !== "pause" && (
              <button
                type="button"
                className="button"
                disabled={busy}
                onClick={() => void send()}
              >
                {session.plan.ready
                  ? "Continuer pour pratiquer"
                  : "Continuer l’entraînement"}
              </button>
            )}
        </>
      )}
      {error && (
        <p role="alert">
          {error}{" "}
          <button
            type="button"
            disabled={busy}
            className="text-button"
            onClick={() => void send()}
          >
            Actualiser
          </button>
        </p>
      )}
    </div>
  );
}

function Guidance({ session }: { session: Session }) {
  const { plan, item } = session;
  return (
    <div className="training-guidance" role="status">
      {!plan.ready &&
        session.exam.status === "locked" &&
        session.completed >= plan.minimum && (
          <p>
            Pour passer l’épreuve, travaillez trois formats, écrivez du code
            sans aide, résolvez les erreurs répétées et réussissez deux
            exercices de suite au premier essai. La maîtrise doit atteindre 80 %
            et la pause du QCM doit être terminée.
          </p>
        )}
      {(!plan.ready || !item?.done) && (
        <p>
          {item?.done && plan.reason !== "exhausted" && (
            <strong>Pour la suite. </strong>
          )}
          {plan.message}{" "}
          {plan.review && <a href="#explanation">Relire l’explication</a>}
        </p>
      )}
    </div>
  );
}
