"use server";

import { accountRequest } from "@/features/auth/profile";

export type Feedback = {
  status: "correct" | "incorrect" | "partial" | "unsupported" | "error";
  message: string;
};

export async function checkAnswer(
  lesson: string,
  code: string,
): Promise<Feedback> {
  if (typeof code !== "string" || code.length > 500)
    return {
      status: "unsupported",
      message: "Limitez votre réponse à 500 caractères.",
    };
  if (!code.trim())
    return {
      status: "incorrect",
      message: "Écrivez une instruction Python avant de vérifier.",
    };
  const response = await accountRequest("lessons/check", "POST", {
    lesson,
    code,
  });
  if (response.ok) return response.json();
  return {
    status: "error",
    message:
      response.status === 403
        ? "Cette leçon est réservée au niveau 1 de Python. Vérifiez votre parcours."
        : "Vérification indisponible. Réessayez dans un instant.",
  };
}
