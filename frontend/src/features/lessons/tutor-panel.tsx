"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import type { Feedback, Practice, Step } from "./progress";
import { lessons, courseFor } from "./curriculum";
import { inlineCode } from "./inline-code";

const labels = {
  hint: "Un indice",
  example: "Un exemple",
  explain: "Reformuler",
  clarify: "À préciser",
};
type Action = Exclude<keyof typeof labels, "clarify">;
type Reply = {
  action: keyof typeof labels;
  reason: string;
  explanation: string;
  question: string;
  sources: { lesson: string; text: string }[];
  outcome: string;
  practice: Practice | null;
  step: Step | null;
};

export function TutorPanel({
  lesson,
  onPractice,
  owner,
  revision,
  saved,
  feedback,
  structured = false,
}: {
  lesson: string;
  onPractice?: (task: Practice | null, step: Step | null) => void;
  owner: string;
  revision: number;
  saved: boolean;
  feedback?: Feedback | null;
  structured?: boolean;
}) {
  const [message, setMessage] = useState("");
  const [reply, setReply] = useState<Reply>();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const controller = useRef<AbortController | null>(null);
  useEffect(() => () => controller.current?.abort(), []);
  async function ask(action: Action, question = "") {
    if (!saved || pending) return;
    setError("");
    setPending(true);
    setReply(undefined);
    const abort = new AbortController();
    controller.current = abort;
    try {
      const result = await fetch("/dashboard/lessons/tutor", {
        method: "POST",
        signal: abort.signal,
        headers: {
          "Content-Type": "application/json",
          "X-Lesson-Owner": owner,
        },
        body: JSON.stringify({ lesson, question, action, revision }),
      });
      if (result.status === 403) {
        setError(
          "L’aide est indisponible pendant les épreuves ou si le niveau a changé.",
        );
        return;
      }
      if (result.status === 409) {
        setError(
          "La leçon a changé. Vérifiez votre code puis redemandez de l’aide.",
        );
        return;
      }
      if (!result.ok) throw new Error();
      const data: Reply = await result.json();
      if (!abort.signal.aborted) {
        setReply(data);
        onPractice?.(data.practice, data.step);
      }
    } catch {
      if (!abort.signal.aborted)
        setError(
          "Aide indisponible. Votre travail est conservé. Réessayez dans un instant.",
        );
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="tutor-panel">
      <p>
        {lesson === "introduction"
          ? "Posez une question sur les deux premiers chapitres."
          : "Posez une question sur la leçon ou demandez un indice."}
      </p>
      {lesson !== "introduction" && (
        <div className="tutor-actions">
          {(["hint", "example", "explain"] as const).map((action) => (
            <button
              key={action}
              disabled={!saved || pending}
              onClick={() => void ask(action)}
            >
              {labels[action]}
            </button>
          ))}
        </div>
      )}
      <form
        onSubmit={(event) => {
          event.preventDefault();
          if (message.trim()) void ask("explain", message.trim());
        }}
      >
        <label htmlFor="tutor-message">Votre question</label>
        <textarea
          id="tutor-message"
          disabled={structured && !saved}
          rows={3}
          maxLength={300}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder={
            structured
              ? "Quel point de la leçon souhaitez-vous éclaircir ?"
              : "À quoi servent les guillemets ?"
          }
        />
        <button
          className="button"
          disabled={!message.trim() || pending || !saved}
        >
          Envoyer
        </button>
      </form>
      <div role="status" aria-label="Réponse du tuteur" aria-busy={pending}>
        {pending ? "Je prépare votre aide…" : error}
        {reply && (
          <div className="tutor-result">
            <strong>
              {reply.reason.startsWith("repeated_")
                ? "Même difficulté, autre exemple"
                : labels[reply.action]}
            </strong>
            <p>{inlineCode(reply.explanation)}</p>
            <p>{inlineCode(reply.question)}</p>
            <small>
              {reply.outcome === "generated"
                ? "Question proposée par l’IA locale"
                : reply.outcome === "abstained"
                  ? "Hors du périmètre du cours"
                  : reply.outcome === "quota"
                    ? "Limite atteinte · aide du cours"
                    : "Aide du cours · sans IA"}
            </small>
            {reply.sources.length > 0 && (
              <details>
                <summary>Sources du cours ({reply.sources.length})</summary>
                {reply.sources.map((source) => {
                  const lesson = [
                    ...lessons,
                    ...courseFor(2).lessons,
                    ...courseFor(3).lessons,
                  ].find((item) => item.id === source.lesson);
                  return (
                    lesson && (
                      <p key={source.lesson}>
                        <Link
                          className="text-link"
                          href={`/dashboard/lessons?lesson=${lesson.id}#explanation`}
                        >
                          {lesson.title}
                        </Link>
                        <br />
                        {inlineCode(source.text)}
                      </p>
                    )
                  );
                })}
              </details>
            )}
          </div>
        )}
      </div>
      <small>
        {lesson === "introduction"
          ? ""
          : !saved
            ? "En attente de la sauvegarde."
            : structured
              ? "Les indices tiennent compte de vos essais sur cet exercice."
              : feedback
                ? "Le tuteur tient compte de la dernière vérification."
                : "Vérifiez votre code pour obtenir un indice ciblé."}{" "}
        La réponse peut contenir des erreurs. Évitez les données personnelles.
      </small>
    </div>
  );
}
