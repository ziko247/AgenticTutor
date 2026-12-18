export const lessonStyles = {
  guided: "Pas à pas",
  standard: "Standard",
  concise: "En bref",
};

export type LessonStyle = keyof typeof lessonStyles;

export function diagnosticStyle(difficulty?: number): LessonStyle {
  if (difficulty === 0) return "guided";
  if (difficulty === 2) return "concise";
  return "standard";
}
