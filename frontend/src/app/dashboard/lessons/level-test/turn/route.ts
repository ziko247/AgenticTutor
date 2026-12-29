import { postLesson } from "../../post-lesson";

export function POST(request: Request) {
  return postLesson(request, "level-test");
}
