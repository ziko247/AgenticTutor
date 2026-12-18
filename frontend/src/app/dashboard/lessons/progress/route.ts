import { accountRequest } from "@/features/auth/profile";
import { verifiedUser } from "@/lib/supabase/server";

export async function PUT(request: Request) {
  // A lesson left open in another tab must never write to a newly signed-in account.
  const {
    data: { user },
  } = await verifiedUser();
  if (!user || request.headers.get("X-Lesson-Owner") !== user.id)
    return new Response(null, { status: 403 });
  const draft = await request.json().catch(() => null);
  if (!draft) return new Response(null, { status: 400 });
  const response = await accountRequest("lessons/progress", "PUT", draft);
  if (!response.ok) return new Response(null, { status: response.status });
  return Response.json(await response.json());
}
