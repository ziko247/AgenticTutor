import type { DiagnosticAttempt } from "@/features/diagnostic/actions";
import type { Language } from "@/lib/languages";

export function hasPythonLessons(
  attempt: DiagnosticAttempt | null | undefined,
  preferredLanguage: Language | null,
) {
  return (
    attempt?.completed &&
    attempt.language === "python" &&
    attempt.placement_level !== null &&
    (preferredLanguage ?? attempt.language) === "python"
  );
}
