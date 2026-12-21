"use client";

import { useEffect, useRef, useState } from "react";
import type { Practice } from "./progress";
import type { Skill } from "./mastery";

export function PracticePanel({
  owner,
  lesson,
  task,
  revision,
  saved,
  onChange,
}: {
  owner: string;
  lesson: string;
  task: Practice;
  revision: number;
  saved: boolean;
  onChange: (task: Practice | null, skill: Skill) => void;
}) {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const start = useRef(0);
  const active = useRef(false);
  useEffect(() => {
    start.current = performance.now();
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);

  async function check(answer: string) {
    if (!answer.trim() || pending || !saved) return;
    setPending(true);
    setError("");
    try {
      const result = await fetch("/dashboard/lessons/practice", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Lesson-Owner": owner,
        },
        body: JSON.stringify({
          lesson,
          revision,
          item: task.item,
          answer,
          response_ms: Math.min(
            3600000,
            Math.round(performance.now() - start.current),
          ),
        }),
      });
      if (result.status === 409) {
        setError("La question a changé. Rechargez la leçon pour reprendre.");
        return;
      }
      if (!result.ok) throw new Error();
      const data = await result.json();
      if (active.current) onChange(data.practice, data.mastery);
    } catch {
      setError(
        "Impossible de vérifier votre réponse. Réessayez dans un instant.",
      );
    } finally {
      setPending(false);
    }
  }
  return (
    <div className="lesson-practice">
      <strong>
        {task.mode === "transfer"
          ? "À vous de prédire"
          : task.mode === "review"
            ? "Une étape à la fois"
            : "Pour progresser"}
      </strong>
      <p>{task.message}</p>
      {task.mode === "example" && (
        <a className="text-link" href="#lesson-chat">
          Voir le tuteur
        </a>
      )}
      {task.mode === "retry" && (
        <a className="text-link" href="#explanation">
          Revoir l’explication
        </a>
      )}
      {task.item && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void check(
              String(new FormData(e.currentTarget).get("prediction") ?? ""),
            );
          }}
        >
          {task.input && (
            <p>
              La personne saisit <code>{task.input}</code>.
            </p>
          )}
          <pre className="lesson-question-code">
            <code>{task.code}</code>
          </pre>
          <label className="lesson-demo">
            Qu’affiche ce programme ?
            <input
              name="prediction"
              maxLength={80}
              required
              pattern=".*\S.*"
              autoComplete="off"
              spellCheck={false}
            />
          </label>
          <button className="button" disabled={!saved || pending}>
            {pending ? "Vérification…" : "Vérifier ma prédiction"}
          </button>
          {error && <p role="alert">{error}</p>}
        </form>
      )}
    </div>
  );
}
