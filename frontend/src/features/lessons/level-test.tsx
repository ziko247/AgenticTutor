"use client";
import { useRef, useState } from "react";

type State = {
  level: number;
  status: "locked" | "ready" | "cooldown" | "active" | "passed";
  required: number;
  completed: number;
  total: number;
  remaining: number;
  threshold: number;
  score?: number;
  topics?: string[];
  series?: number;
  position?: number;
  retry_at: string | null;
  next_level?: number | null;
  question?: { code: string; prompt: string };
};

export function LevelTest({
  initial,
  owner,
}: {
  initial: State;
  owner: string;
}) {
  const [state, setState] = useState(initial);
  const [answer, setAnswer] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  async function send(action: "start" | "answer" | "read") {
    if (busy) return;
    setBusy(true);
    try {
      const response = await fetch("/dashboard/lessons/level-test/turn", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Lesson-Owner": owner,
        },
        body: JSON.stringify({
          level: state.level,
          action,
          series: state.series,
          position: state.position,
          answer: action === "answer" ? answer.trim() : undefined,
        }),
      });
      if (!response.ok) throw new Error();
      setState(await response.json());
      setAnswer("");
      requestAnimationFrame(() => heading.current?.focus());
    } catch {
      setError(
        "Le test a changé ou la connexion a été interrompue. Rechargez la page pour vérifier la dernière réponse enregistrée.",
      );
    } finally {
      setBusy(false);
    }
  }
  const active = state.status === "active";
  return (
    <section>
      <h2 ref={heading} tabIndex={-1}>
        {active
          ? `Question ${state.position} sur ${state.total}`
          : state.status === "passed"
            ? "Épreuve réussie"
            : state.score !== undefined
              ? "Épreuve à reprendre"
              : "Avant de commencer"}
      </h2>
      {state.score !== undefined && (
        <div className="exam-result" role="status">
          <strong>
            Résultat · {state.score}/{state.total}
          </strong>
          {!!state.topics?.length && (
            <p>À revoir · {state.topics.join(", ")}.</p>
          )}
        </div>
      )}
      {state.status === "passed" ? (
        <>
          <p>
            {state.next_level
              ? `Votre compte est passé au niveau ${state.next_level}. Votre diagnostic initial reste consultable dans votre profil.`
              : "Vous avez validé le dernier niveau du parcours Python."}
          </p>
          <a
            className="button"
            href={state.next_level ? "/dashboard/lessons" : "/dashboard"}
          >
            {state.next_level
              ? "Ouvrir le niveau " + state.next_level
              : "Revoir mes résultats"}
          </a>
        </>
      ) : (
        <>
          {!active && (
            <>
              <p>
                {state.completed}/{state.required} leçons validées. Il faut{" "}
                {state.threshold} bonnes réponses sur {state.total} pour
                réussir. Chaque question vaut un point.
              </p>
              <p>
                Vous disposez de trois tentatives sur 24 heures. Seule la
                dernière réponse enregistre une tentative. Vous pouvez quitter
                le test et reprendre à la prochaine question.
              </p>
              <p>
                <strong>
                  {state.remaining} tentative{state.remaining === 1 ? "" : "s"}{" "}
                  disponible{state.remaining === 1 ? "" : "s"}
                </strong>
              </p>
            </>
          )}
          {state.status === "locked" && (
            <p>Validez toutes les leçons de ce niveau pour ouvrir le test.</p>
          )}
          {state.status === "ready" && (
            <button
              className="button"
              disabled={busy || !!error}
              onClick={() => void send("start")}
            >
              {state.score === undefined
                ? "Commencer le test"
                : "Nouvelle tentative"}
            </button>
          )}
          {state.status === "cooldown" && state.retry_at && (
            <>
              <p>
                Prochaine tentative le{" "}
                {new Intl.DateTimeFormat("fr-FR", {
                  dateStyle: "long",
                  timeStyle: "short",
                  timeZone: "Africa/Casablanca",
                }).format(new Date(state.retry_at))}{" "}
                (heure de Casablanca).
              </p>
              <button
                className="button"
                disabled={busy}
                onClick={() => void send("read")}
              >
                Actualiser la disponibilité
              </button>
            </>
          )}
          {state.question && (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (answer.trim()) void send("answer");
              }}
            >
              <progress
                aria-label="Réponses enregistrées"
                value={(state.position ?? 1) - 1}
                max={state.total}
              />
              <p>{state.question.prompt}</p>
              <pre className="lesson-question-code">
                <code>{state.question.code}</code>
              </pre>
              <label className="lesson-draft">
                {state.question.code.includes("___")
                  ? "Partie manquante"
                  : "Sortie exacte"}
                <textarea
                  rows={2}
                  required
                  maxLength={100}
                  autoCapitalize="off"
                  autoCorrect="off"
                  spellCheck={false}
                  value={answer}
                  disabled={busy}
                  onChange={(e) => setAnswer(e.target.value)}
                />
              </label>
              <p>
                Chaque réponse est définitive. La note apparaît après la
                dernière question.
              </p>
              <button
                className="button"
                disabled={!answer.trim() || busy || !!error}
              >
                {state.position === state.total
                  ? "Terminer le test"
                  : "Enregistrer et continuer"}
              </button>
            </form>
          )}
          {error && <p role="alert">{error}</p>}
        </>
      )}
    </section>
  );
}
