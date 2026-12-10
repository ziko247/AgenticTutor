import { Brand } from "@/components/brand";
import { signOut } from "@/features/auth/actions";
import { AccountMenu } from "@/components/account-menu";
import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { hasPythonLessons } from "@/features/lessons/access";
import { lessonsPath } from "@/features/lessons/python-level-one";
import { BookOpen } from "lucide-react";
import Link from "next/link";
import "@/styles/dashboard.css";
export default async function Layout({
  children,
}: {
  children: React.ReactNode;
}) {
  const session = await account();
  if (!session)
    return (
      <main id="main" className="container dashboard-main">
        <h1>Votre espace est temporairement indisponible</h1>
        <p>Rechargez la page pour réessayer.</p>
        <form action={signOut}>
          <button className="text-button" type="submit">
            Se déconnecter
          </button>
        </form>
      </main>
    );
  const { attempt } = await loadDiagnostic();
  return (
    <>
      <header className="dashboard-header">
        <div className="container dashboard-header-inner">
          <Brand href="/dashboard" />
          <nav aria-label="Espace étudiant">
            {hasPythonLessons(attempt, session.profile.preferred_language) && (
              <Link
                href={lessonsPath}
                className="button quiet dashboard-lessons-link"
              >
                <BookOpen size={17} aria-hidden="true" />
                Leçons
              </Link>
            )}
            <AccountMenu name={session.profile.display_name} />
          </nav>
        </div>
      </header>
      {children}
    </>
  );
}
