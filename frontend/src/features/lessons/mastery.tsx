import Link from "next/link";
import { lessons } from "./curriculum";

const states = {
  unknown: "Non évaluée",
  initial: "Premier repère",
  review: "À retravailler",
  developing: "À consolider",
  likely: "Acquis probable",
};
const formats = { check: "code", quiz: "QCM", transfer: "prédiction" };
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
};
export type Mastery = {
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

function SkillRow({ skill }: { skill: Skill }) {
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
        {n > 0 && skill.updated_at ? (
          <>
            <p>
              {skill.successes} sur {n} au premier essai ({skill.success_rate}{" "}
              %). {skill.forms.map((f) => formats[f]).join(" · ")}
            </p>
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
            Une réponse autonome au code, au QCM ou à une prédiction donnera un
            premier repère.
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
      </p>
      {profile.recommendation && (
        <Recommendation next={profile.recommendation} />
      )}
      {profile.skills.map((skill) => (
        <SkillRow key={skill.lesson} skill={skill} />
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
