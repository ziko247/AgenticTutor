"use client";

import { useActionState } from "react";
import { BookOpen } from "lucide-react";
import { saveLessonStyle } from "@/features/auth/profile-actions";
import { lessonStyles, type LessonStyle } from "./styles";

export function LessonStyleSettings({
  diagnostic,
  override,
  revision,
}: {
  diagnostic: LessonStyle;
  override: LessonStyle | null;
  revision: number;
}) {
  const [message, save, pending] = useActionState(saveLessonStyle, "");
  const automatic = override == null;

  return (
    <section className="settings-appearance" aria-labelledby="lesson-settings">
      <h2 id="lesson-settings">Leçons Python</h2>
      <form action={save}>
        <input type="hidden" name="revision" value={revision} />
        <div className="settings-row">
          <BookOpen size={22} aria-hidden="true" />
          <div>
            <strong id="auto-label">Suivre le diagnostic</strong>
            <p id="auto-description">
              {automatic
                ? `Vos leçons utilisent le style « ${lessonStyles[diagnostic]} ». Désactivez cette option pour en choisir un autre.`
                : `Réactivez cette option pour retrouver le style « ${lessonStyles[diagnostic]} ».`}
            </p>
          </div>
          <button
            type="submit"
            role="switch"
            aria-checked={automatic}
            aria-labelledby="auto-label"
            aria-describedby="auto-description"
            name="lesson_style"
            value={automatic ? diagnostic : "auto"}
            disabled={pending}
          >
            <span />
          </button>
        </div>
        {!automatic && (
          <fieldset className="lesson-style-options">
            <legend>Style d’explication</legend>
            {Object.entries(lessonStyles).map(([id, label]) => (
              <button
                key={id}
                type="submit"
                name="lesson_style"
                value={id}
                aria-pressed={override === id}
                disabled={pending}
              >
                {label}
              </button>
            ))}
          </fieldset>
        )}
        <p role="status">{pending ? "Enregistrement…" : message}</p>
      </form>
    </section>
  );
}
