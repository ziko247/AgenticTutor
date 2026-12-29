import Link from "next/link";
import { lessons } from "./curriculum";

const states = {
  unknown: "Non évaluée",
  initial: "Premier repère",
  review: "À retravailler",
  developing: "À consolider",
  likely: "Acquis probable",
};
const formats = { check: "code", quiz: "QCM", transfer: "lecture de code" };
const difficulties: Record<string, string> = {
  missing_quotes: "Délimiter le texte avec des guillemets",
  missing_print: "Afficher le résultat avec print",
  literal: "Recopier le texte attendu",
  assignment: "Affecter une valeur au bon nom",
  variable: "Réutiliser le nom de la variable",
  quoted_name: "Distinguer le nom de la variable de sa valeur",
  initial_value: "Choisir la valeur de départ",
  operands: "Choisir les termes du calcul",
  prefix: "Vérifier le début du message et les espaces",
  missing_input: "Lire une réponse avec input",
  integer_operand: "Ajouter le bon entier",
  missing_conversion: "Convertir la saisie en entier",
  addition: "Combiner les deux termes avec +",
};

const sessionDate = new Intl.DateTimeFormat("fr-FR", {
  dateStyle: "medium",
  timeStyle: "short",
  timeZone: "Africa/Casablanca",
});
export type Skill = {
  lesson: string;
  status: keyof typeof states;
  estimate: number | null;
  success_rate: number | null;
  successes: number;
  observations: number;
  forms: (keyof typeof formats)[];
  assisted: number;
  hints: number;
  updated_at: string | null;
  timeline: {
    form: keyof typeof formats;
    correct: boolean;
    estimate: number;
    at: string;
  }[];
};
export type Mastery = {
  training: { correct: number; total: number } | null;
  exam_score: number | null;
  activity: {
    sessions: number;
    recent: {
      start: string;
      end: string;
      lessons: string[];
      attempts: number;
      requests: number;
    }[];
    recurring: { lesson: string; reason: string; count: number }[];
  };
  skills: Skill[];
  progress: { lesson: string; completed: boolean; section: string }[];
  recommendation: {
    lesson: string;
    reason: "prerequisite" | "practice" | "continue" | "discover" | "review";
    section: string;
    before?: string;
  } | null;
};

function title(id?: string) {
  return lessons.find((lesson) => lesson.id === id)?.title;
}

function Recommendation({
  next,
}: {
  next: NonNullable<Mastery["recommendation"]>;
}) {
  const reasons = {
    prerequisite: `Avant « ${title(next.before)} », essayez un nouveau cas sur cette notion.`,
    practice: "Un autre exemple vous attend pour vérifier votre raisonnement.",
    continue:
      "Vous avez déjà travaillé cette notion. Terminez le code et la vérification.",
    discover:
      next.lesson === "print"
        ? "Commencez ici pour obtenir un premier repère."
        : "Vous avez terminé les leçons nécessaires pour commencer celle-ci.",
    review:
      "Vous avez terminé les deux chapitres. Cette notion mérite encore un peu de pratique.",
  };
  return (
    <div className="mastery-next">
      <div>
        <h3>Notre suggestion</h3>
        <p>{reasons[next.reason]}</p>
      </div>
      <Link
        className="text-link"
        prefetch={false}
        href={`/dashboard/lessons?lesson=${next.lesson}#${next.section}`}
      >
        {next.reason === "review" ? "Revoir" : "Ouvrir"} « {title(next.lesson)}{" "}
        »
      </Link>
    </div>
  );
}

function Sessions({ activity }: { activity: Mastery["activity"] }) {
  if (!activity?.sessions) return null;
  return (
    <details className="mastery-method">
      <summary>Mes séances ({activity.sessions})</summary>
      <p>
        Une nouvelle séance commence après 30 minutes sans activité enregistrée.
        Voici les trois dernières au maximum, à l’heure de Casablanca.
      </p>
      <ol className="mastery-history">
        {activity.recent.map((s) => (
          <li key={s.start}>
            <strong>
              {sessionDate.formatRange(new Date(s.start), new Date(s.end))}
            </strong>
            <p>{s.lessons.map(title).join(" · ")}</p>
            <p>
              {s.attempts}{" "}
              {s.attempts === 1 ? "réponse envoyée" : "réponses envoyées"} ·{" "}
              {s.requests} {s.requests === 1 ? "demande" : "demandes"} d’aide
            </p>
          </li>
        ))}
      </ol>
    </details>
  );
}

function SkillRow({
  skill,
  recurring,
}: {
  skill: Skill;
  recurring: Mastery["activity"]["recurring"];
}) {
  const n = skill.observations;
  return (
    <details className="mastery-row">
      <summary>
        <strong>{title(skill.lesson)}</strong>
        <span className="mastery-value">
          {skill.estimate !== null && (
            <meter
              min={0}
              max={100}
              value={skill.estimate}
              aria-label="Maîtrise estimée"
            />
          )}
          {skill.estimate !== null ? skill.estimate + " %" : "—"}
        </span>
        <span>{states[skill.status]}</span>
        <span className="mastery-count">
          {n} {n === 1 ? "question" : "questions"}
        </span>
      </summary>
      <div className="mastery-evidence">
        {recurring.map(({ reason, count }) => (
          <p key={reason}>
            <strong>À revoir</strong> · {difficulties[reason]} ({count}{" "}
            programmes distincts)
          </p>
        ))}
        {n > 0 && skill.updated_at ? (
          <>
            <p>
              {skill.successes} sur {n} au premier essai ({skill.success_rate}{" "}
              %). {skill.forms.map((f) => formats[f]).join(" · ")}
            </p>
            {skill.timeline?.length > 0 && (
              <ol
                className="mastery-history"
                aria-label="Évolution de la maîtrise"
              >
                {skill.timeline.map((point, i) => (
                  <li key={i}>
                    {sessionDate.format(new Date(point.at))} ·{" "}
                    {formats[point.form]} ·{" "}
                    {point.correct ? "réponse juste" : "erreur"} ·{" "}
                    <strong>{point.estimate} %</strong>
                  </li>
                ))}
              </ol>
            )}
            <p>
              Dernière observation le{" "}
              <time dateTime={skill.updated_at}>
                {new Date(skill.updated_at).toLocaleDateString("fr-FR", {
                  dateStyle: "long",
                  timeZone: "Africa/Casablanca",
                })}
              </time>
              .
            </p>
          </>
        ) : (
          <p>
            Pour obtenir un premier repère, essayez sans aide l’exercice de
            programmation, le QCM ou la lecture de code.
          </p>
        )}
        {(skill.assisted > 0 || skill.hints > 0) && (
          <p>
            {skill.assisted}{" "}
            {skill.assisted === 1
              ? "question avec aide écartée du calcul"
              : "questions avec aide écartées du calcul"}{" "}
            · {skill.hints}{" "}
            {skill.hints === 1 ? "indice reçu" : "indices reçus"}
          </p>
        )}
      </div>
    </details>
  );
}

export function MasteryOverview({ profile }: { profile: Mastery }) {
  return (
    <section
      className="mastery-overview"
      id="mastery"
      aria-labelledby="mastery-title"
    >
      <h2 id="mastery-title">Mes acquis en Python</h2>
      <p>
        Ouvrez une notion pour voir les réponses qui comptent dans votre
        estimation.
        {profile.training &&
          profile.training.total > 0 &&
          " Pour « Afficher un message », ce bilan porte sur les activités libres. Les résultats de l’entraînement et de l’épreuve figurent dans la rubrique Leçons."}
      </p>
      {profile.recommendation && (
        <Recommendation next={profile.recommendation} />
      )}
      <Sessions activity={profile.activity} />
      {profile.skills.map((skill) => (
        <SkillRow
          key={skill.lesson}
          skill={skill}
          recurring={
            profile.activity?.recurring.filter(
              (r) => r.lesson === skill.lesson,
            ) ?? []
          }
        />
      ))}
      <details className="mastery-method">
        <summary>Comment lire ces estimations ?</summary>
        <p>
          Le modèle bayésien tient compte de l’ordre des réponses et du type de
          question. Il retient le premier essai évaluable de chaque tâche. Un
          exercice fait avec aide reste dans votre progression. Une nouvelle
          question sans indice permet de vérifier vos acquis.
        </p>
        <p>
          Avec une ou deux réponses, l’estimation peut beaucoup changer. Les
          paramètres sont provisoires. Votre niveau et les leçons terminées
          restent inchangés.
        </p>
      </details>
    </section>
  );
}
