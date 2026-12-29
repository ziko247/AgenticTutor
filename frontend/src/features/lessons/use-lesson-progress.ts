import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import type { Draft, Progress } from "./progress";

export function useLessonProgress(
  owner: string,
  lesson: string,
  initial: Progress | undefined,
  onComplete: () => void,
) {
  const router = useRouter();
  const editor = useRef<HTMLTextAreaElement>(null);
  const draft = useRef<Draft>({
    lesson,
    code: initial?.code ?? "",
    answer: initial?.answer ?? null,
    checked: initial?.checked ?? false,
    caret: initial?.caret ?? 0,
    section: initial?.section ?? "lesson-title",
    revision: initial?.revision ?? 0,
  });
  const [practice, setPractice] = useState(initial?.practice ?? null);
  const [step, setStep] = useState(initial?.step ?? null);
  const [mastery, setMastery] = useState(initial?.mastery ?? null);
  const [answer, setAnswer] = useState(initial?.answer ?? null);
  const [feedback, setFeedback] = useState(initial?.feedback);
  const [completed, setCompleted] = useState(initial?.completed ?? false);
  const [state, setState] = useState<"saving" | "saved" | "error" | "conflict">(
    initial ? "saved" : "saving",
  );
  const timer = useRef<number | undefined>(undefined);
  const inFlight = useRef<Promise<boolean> | null>(null);
  const conflict = useRef(false);
  const dirty = useRef(false);
  const submission = useRef(false);
  const solution = useRef(false);
  const quiz = useRef(false);
  const started = useRef<number | null>(null);
  const [revision, setRevision] = useState(initial?.revision ?? 0);

  const save = useCallback(() => {
    window.clearTimeout(timer.current);
    if (conflict.current) return Promise.resolve(false);
    if (!dirty.current) return inFlight.current ?? Promise.resolve(true);
    dirty.current = false;
    const revision = ++draft.current.revision;
    const submit = submission.current;
    const opened = solution.current;
    const answered = quiz.current;
    const response_ms =
      submit && started.current !== null
        ? Math.min(3600000, Math.round(performance.now() - started.current))
        : null;
    submission.current = solution.current = quiz.current = false;
    if (submit) started.current = null;
    setState("saving");
    const pending = fetch("/dashboard/lessons/progress", {
      method: "PUT",
      keepalive: true,
      headers: { "Content-Type": "application/json", "X-Lesson-Owner": owner },
      body: JSON.stringify({
        ...draft.current,
        submit,
        solution: opened,
        quiz: answered,
        response_ms,
      }),
    })
      .then(async (response) => {
        if (!response.ok) {
          if (response.status === 409 && revision === draft.current.revision)
            conflict.current = true;
          throw new Error();
        }
        const result: Pick<
          Progress,
          "completed" | "feedback" | "practice" | "mastery" | "step"
        > = await response.json();
        if (result.completed) {
          setCompleted(true);
          onComplete();
        }
        if (revision === draft.current.revision && !dirty.current) {
          setRevision(revision);
          setFeedback(result.feedback);
          setPractice(result.practice);
          setStep(result.step);
          if (result.mastery) setMastery(result.mastery);
          setState("saved");
        }
        return true;
      })
      .catch(() => {
        if (revision === draft.current.revision) {
          if (submit && draft.current.checked) submission.current = true;
          if (opened) solution.current = true;
          if (answered) quiz.current = true;
          dirty.current = true;
          setState(conflict.current ? "conflict" : "error");
        }
        return false;
      })
      .finally(() => {
        if (inFlight.current === pending) inFlight.current = null;
      });
    inFlight.current = pending;
    return pending;
  }, [owner, onComplete]);

  const update = useCallback(
    (change: Partial<Draft>, immediate = false) => {
      if (conflict.current) return;
      Object.assign(draft.current, change);
      dirty.current = true;
      window.clearTimeout(timer.current);
      if (immediate) void save();
      else {
        setState("saving");
        timer.current = window.setTimeout(save, 400);
      }
    },
    [save],
  );

  useEffect(() => {
    const input = editor.current!;
    input.setSelectionRange(draft.current.caret, draft.current.caret);
    const visit = window.setTimeout(() => {
      // Only a first visit needs a draft. Reopening a saved lesson is read-only.
      if (draft.current.revision === 0 && !dirty.current && !inFlight.current)
        update({}, true);
    }, 0);
    function flush() {
      if (dirty.current) void save();
    }
    function hide() {
      if (document.hidden) flush();
    }
    function allowExit(saved: boolean) {
      return (
        saved ||
        window.confirm(
          "Votre travail n’a pas été enregistré. Quitter quand même ?",
        )
      );
    }
    let leaving = false;
    function signOut(event: SubmitEvent) {
      const form = event.target;
      if (
        leaving ||
        !(form instanceof HTMLFormElement) ||
        !form.closest(".account-menu") ||
        (!dirty.current && !inFlight.current)
      )
        return;
      event.preventDefault();
      event.stopPropagation();
      void save().then((ok) => {
        if (form.isConnected && allowExit(ok)) {
          leaving = true;
          form.requestSubmit();
        }
      });
    }
    function navigate(event: MouseEvent) {
      const link =
        event.target instanceof Element ? event.target.closest("a") : null;
      if (
        !link ||
        link.origin !== location.origin ||
        event.defaultPrevented ||
        event.button !== 0 ||
        event.metaKey ||
        event.ctrlKey ||
        event.shiftKey ||
        event.altKey ||
        link.target ||
        (!dirty.current && !inFlight.current)
      )
        return;
      event.preventDefault();
      void save().then((ok) => {
        if (allowExit(ok)) router.push(link.pathname + link.search + link.hash);
      });
    }
    // Remember the section during reading, ignoring automatic jumps to anchors.
    let reading = false;
    function start() {
      reading = true;
    }
    function scrollKey(event: KeyboardEvent) {
      if (
        event.target !== input &&
        [
          "ArrowDown",
          "ArrowUp",
          "PageDown",
          "PageUp",
          "Home",
          "End",
          " ",
        ].includes(event.key)
      )
        start();
    }
    function position() {
      if (!reading) return;
      reading = false;
      const sections = document.querySelectorAll<HTMLElement>(
        ".lesson-reading section[id]",
      );
      let section = "lesson-title";
      for (const item of sections)
        if (item.getBoundingClientRect().top < innerHeight * 0.35)
          section = item.id;
      if (section !== draft.current.section) update({ section });
    }
    window.addEventListener("wheel", start);
    window.addEventListener("keydown", scrollKey);
    window.addEventListener("touchmove", start);
    window.addEventListener("scrollend", position);
    window.addEventListener("pagehide", flush);
    document.addEventListener("visibilitychange", hide);
    document.addEventListener("click", navigate, true);
    document.addEventListener("submit", signOut, true);
    return () => {
      window.clearTimeout(visit);
      window.clearTimeout(timer.current);
      flush();
      window.removeEventListener("wheel", start);
      window.removeEventListener("keydown", scrollKey);
      window.removeEventListener("touchmove", start);
      window.removeEventListener("scrollend", position);
      window.removeEventListener("pagehide", flush);
      document.removeEventListener("visibilitychange", hide);
      document.removeEventListener("click", navigate, true);
      document.removeEventListener("submit", signOut, true);
    };
  }, [router, save, update]);

  return {
    editor,
    mastery,
    setMastery,
    practice,
    setPractice,
    step,
    setStep,
    openSolution() {
      solution.current = true;
      update({}, true);
    },
    revision,
    answer,
    feedback,
    completed,
    state,
    save,
    edit(input: HTMLTextAreaElement) {
      submission.current = false;
      started.current ??= performance.now();
      setFeedback(null);
      setPractice(null);
      setStep(null);
      update({
        code: input.value,
        caret: input.selectionStart,
        checked: false,
        section: "exercise",
      });
    },
    check() {
      submission.current = true;
      update({ checked: true, section: "exercise" }, true);
    },
    choose(answer: number) {
      quiz.current = true;
      setAnswer(answer);
      update({ answer, section: "quiz" }, true);
    },
    move(input: HTMLTextAreaElement) {
      if (input.selectionStart !== draft.current.caret)
        update({ caret: input.selectionStart, section: "exercise" });
    },
  };
}
