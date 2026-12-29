import { accountRequest } from "@/features/auth/profile";
import { verifiedUser } from "@/lib/supabase/server";

export async function postLesson(
  request: Request,
  path: "tutor" | "practice" | "training" | "level-test",
) {
  const {
    data: { user },
  } = await verifiedUser();
  if (!user || request.headers.get("X-Lesson-Owner") !== user.id)
    return new Response(null, { status: 403 });
  const body = await request.json().catch(() => null);
  if (!body) return new Response(null, { status: 400 });
  const result = await accountRequest(`lessons/${path}`, "POST", body);
  if (!result.ok) return new Response(null, { status: result.status });
  return Response.json(await result.json());
}
