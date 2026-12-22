"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";
import Lenis from "lenis";

export function SmoothScroll() {
  const lessonPage = usePathname() === "/dashboard/lessons";
  useEffect(() => {
    const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
    let lenis: Lenis | undefined;

    function update() {
      lenis?.destroy();
      lenis = undefined;
      if (!preference.matches) {
        lenis = new Lenis({
          autoRaf: true,
          // Lenis ignores ?lesson= and would scroll the old lesson during navigation.
          anchors: !lessonPage,
          allowNestedScroll: true,
          stopInertiaOnNavigate: true,
        });
      }
    }

    update();
    preference.addEventListener("change", update);
    return () => {
      preference.removeEventListener("change", update);
      lenis?.destroy();
    };
  }, [lessonPage]);

  return null;
}
