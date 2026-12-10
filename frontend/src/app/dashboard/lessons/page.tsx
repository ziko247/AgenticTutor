import { account } from "@/features/auth/account";
import { loadDiagnostic } from "@/features/diagnostic/actions";
import { hasPythonLessons } from "@/features/lessons/access";
import { PrintKnowledgeCheck } from "@/features/lessons/print-knowledge-check";
import { ArrowLeft, MessageSquare } from "lucide-react";
import Link from "next/link";
import { redirect } from "next/navigation";
import "@/styles/lessons.css";

export const metadata = { title: "Leçons Python" };

export default async function LessonsPage() {
  const [session, { attempt }] = await Promise.all([
    account(),
    loadDiagnostic(),
  ]);
  if (
    !session ||
    !hasPythonLessons(attempt, session.profile.preferred_language)
  )
    redirect("/dashboard");

  return (
    <main id="main" className="container lessons-page">
      <h1 className="sr-only">Leçons Python</h1>
      <div className="lessons-bar">
        <Link href="/dashboard" className="text-link lessons-back">
          <ArrowLeft size={16} aria-hidden="true" />
          Tableau de bord
        </Link>
        <span>Python, niveau 1</span>
      </div>

      <div className="lessons-grid">
        <nav className="lessons-outline" aria-label="Sommaire du niveau">
          <h2>Sommaire du niveau</h2>
          <div className="lessons-module">
            <h3>Premiers programmes</h3>
            <ol>
              <li aria-current="true">Afficher un message</li>
              <li>Donner un nom à une valeur</li>
              <li>Calculer avec des variables</li>
            </ol>
          </div>
          <ul className="lessons-upcoming">
            <li>Texte et interaction</li>
            <li>Décisions et répétitions</li>
            <li>Réutiliser son code</li>
            <li>Test de passage</li>
          </ul>
        </nav>

        <article className="lesson-reading" aria-labelledby="lesson-title">
          <header>
            <p className="lesson-module-name">Premiers programmes</p>
            <h2 id="lesson-title">Afficher un message</h2>
          </header>

          <section
            className="lesson-objective"
            aria-labelledby="lesson-objective"
          >
            <h3 id="lesson-objective">Objectif et prérequis</h3>
            <p>
              Afficher un texte ou un nombre avec <code>print()</code> et lire
              la sortie. Vous pouvez commencer sans expérience en Python.
            </p>
          </section>

          <section aria-labelledby="lesson-explanation">
            <h3 id="lesson-explanation">Explication</h3>
            <p>
              Python affiche ce qu’on place dans les parenthèses de{" "}
              <code>print()</code>. Mettez le texte entre guillemets. Un nombre
              peut être écrit directement.
            </p>
          </section>

          <section aria-labelledby="lesson-example">
            <h3 id="lesson-example">Exemple guidé</h3>
            <div className="lesson-code">
              <p>Python</p>
              <pre>
                <code>{'print("Bonjour, Python !")'}</code>
              </pre>
              <div className="lesson-output">
                <span>Sortie</span>
                <samp>Bonjour, Python !</samp>
              </div>
            </div>
            <p>
              Les guillemets délimitent le message dans le code. La sortie
              affiche le texte seul.
            </p>
          </section>

          <section aria-labelledby="lesson-exercise">
            <h3 id="lesson-exercise">Exercice</h3>
            <p>
              Écrivez l’instruction qui affiche{" "}
              <samp>Je débute en Python.</samp>
            </p>
            <label className="lesson-draft">
              Votre instruction Python
              <textarea rows={2} autoCapitalize="off" spellCheck={false} />
            </label>
            <details className="lesson-disclosure">
              <summary>Voir un indice</summary>
              <p>
                Commencez par <code>print(</code> et placez le message entre
                guillemets.
              </p>
            </details>
            <details className="lesson-disclosure">
              <summary>Afficher la correction</summary>
              <pre>
                <code>{'print("Je débute en Python.")'}</code>
              </pre>
            </details>
          </section>

          <section aria-labelledby="lesson-verification">
            <h3 id="lesson-verification">Vérification</h3>
            <PrintKnowledgeCheck />
          </section>

          <section aria-labelledby="lesson-next">
            <h3 id="lesson-next">Suite</h3>
            <p>
              <strong>Donner un nom à une valeur.</strong> La leçon suivante
              aborde les variables pour retrouver et afficher une valeur.
            </p>
          </section>
        </article>

        <aside className="lessons-support" aria-label="Aide à la leçon">
          <section aria-labelledby="lesson-tips">
            <h2 id="lesson-tips">Conseils</h2>
            <p>
              Si un message ne s’affiche pas, vérifiez que vous avez fermé les
              guillemets et la parenthèse.
            </p>
            <p>
              Utilisez les guillemets droits du clavier, comme dans l’exemple.
            </p>
          </section>
          <section className="lesson-chat" aria-labelledby="lesson-chat">
            <h2 id="lesson-chat">
              <MessageSquare size={17} aria-hidden="true" />
              Tuteur
            </h2>
            <p>Chat à venir</p>
          </section>
        </aside>
      </div>
    </main>
  );
}
