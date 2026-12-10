export const lessonsPath = "/dashboard/lessons";

export type KnowledgeQuestion = {
  code: string;
  options: string[];
  answer: string;
  success: string;
  hint: string;
};

type Lesson = {
  id: string;
  title: string;
  objective: string;
  explanation: string;
  example: string;
  output: string;
  takeaway: string;
  exercise: string;
  hint: string;
  solution: string;
  question: KnowledgeQuestion;
  tips: string[];
};

export const firstChapter: Lesson[] = [
  {
    id: "affichage",
    title: "Afficher un message",
    objective:
      "Afficher un texte ou un nombre avec print() et lire la sortie. Vous pouvez commencer sans expérience en Python.",
    explanation:
      "Python affiche ce qu’on place dans les parenthèses de print(). Mettez le texte entre guillemets. Un nombre peut être écrit directement.",
    example: 'print("Bonjour, Python !")',
    output: "Bonjour, Python !",
    takeaway:
      "Les guillemets délimitent le message dans le code. La sortie affiche le texte seul.",
    exercise: "Écrivez l’instruction qui affiche « Je débute en Python. »",
    hint: "Commencez par print( et placez le message entre guillemets.",
    solution: 'print("Je débute en Python.")',
    question: {
      code: "print(7)",
      options: ["7", "print(7)", "Rien ne s’affiche"],
      answer: "7",
      success: "Bonne réponse. Le nombre 7 s’affiche.",
      hint: "Quelle valeur se trouve dans les parenthèses ?",
    },
    tips: [
      "Si le message ne s’affiche pas, vérifiez les guillemets et la parenthèse.",
      "Utilisez les guillemets droits du clavier, comme dans l’exemple.",
    ],
  },
  {
    id: "variables",
    title: "Donner un nom à une valeur",
    objective:
      "Associer un nombre à une variable et afficher sa valeur. Il suffit de savoir utiliser print().",
    explanation:
      "Dans livres = 3, le signe = associe le nom livres à la valeur 3. Python peut retrouver cette valeur chaque fois que vous utilisez ce nom.",
    example: "livres = 3\nprint(livres)",
    output: "3",
    takeaway:
      "Si vous remplacez 3 par 5 dans la première ligne, le même print(livres) affiche 5.",
    exercise:
      "Associez la valeur 6 au nom pages. Affichez-la en utilisant ce nom.",
    hint: "Écrivez pages à gauche de =, puis utilisez ce même nom dans print().",
    solution: "pages = 6\nprint(pages)",
    question: {
      code: "points = 4\nprint(points)",
      options: ["points", "4", "Rien ne s’affiche"],
      answer: "4",
      success:
        "Bonne réponse. Python lit la valeur associée à points et affiche 4.",
      hint: "Quelle valeur la première ligne associe-t-elle au nom points ?",
    },
    tips: [
      "Choisissez un nom qui rappelle la valeur, comme pages ou points.",
      'print(pages) affiche la valeur. print("pages") affiche le mot pages.',
    ],
  },
  {
    id: "calculs",
    title: "Calculer avec des variables",
    objective:
      "Additionner deux valeurs nommées, mémoriser le résultat et l’afficher. Vous devez savoir créer une variable.",
    explanation:
      "Python lit les valeurs des noms placés de part et d’autre de +, puis calcule la somme. Une affectation permet de donner un nom au résultat.",
    example: "matin = 4\nsoir = 3\ntotal = matin + soir\nprint(total)",
    output: "7",
    takeaway:
      "Si la valeur de soir change, Python recalcule total lorsqu’il exécute le programme.",
    exercise:
      "Créez les variables romans = 2 et bandes_dessinees = 5. Additionnez-les dans une variable total, puis affichez total.",
    hint: "Pour calculer la somme, placez les deux noms de variables autour de +.",
    solution:
      "romans = 2\nbandes_dessinees = 5\ntotal = romans + bandes_dessinees\nprint(total)",
    question: {
      code: "points = 8\nbonus = 2\nprint(points + bonus)",
      options: ["8", "82", "10"],
      answer: "10",
      success:
        "Bonne réponse. Python additionne les deux nombres et affiche 10.",
      hint: "Remplacez chaque nom par sa valeur, puis effectuez l’addition.",
    },
    tips: [
      "Gardez les nombres sans guillemets pour les additionner.",
      "Affichez les deux valeurs séparément si la somme vous surprend.",
    ],
  },
];

export function lessonHref(lesson: Lesson) {
  return lesson === firstChapter[0]
    ? lessonsPath
    : lessonsPath + "?lesson=" + lesson.id;
}
