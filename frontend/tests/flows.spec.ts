import { diagnosticBanks } from "../src/features/diagnostic/banks";
import { profileQuestions } from "../src/features/diagnostic/questions";
import { test, expect, type Page } from "@playwright/test";
async function createAccount(page: Page) {
  const email = "diagnostic-" + crypto.randomUUID() + "@example.invalid";
  await page.goto("/sign-up");
  await page.locator("#name").fill("Test");
  await page.locator("#email").fill(email);
  await page.locator("#password").fill("test-only-123");
  await page
    .getByRole("button", { name: "Créer mon compte", exact: true })
    .click();
  await expect(page).toHaveURL(/\/onboarding$/);
  return email;
}

test("print training keeps hints across reload and locks quizzes after three failures", async ({
  page,
}) => {
  test.setTimeout(140_000);
  await completePythonBeginner(page, 1);
  await page.goto("/dashboard/lessons?lesson=print");
  const panel = page.getByRole("region", { name: "Entraînement guidé" });
  const answer = panel.getByLabel("Votre instruction");
  const submit = panel.getByRole("button", { name: "Vérifier ma réponse" });
  const next = panel.getByRole("button", { name: "Continuer l’entraînement" });
  await expect(panel).toContainText("Bienvenue");
  await answer.fill("print(Bienvenue)");
  await submit.click();
  await expect(panel).toContainText("Indice 1.");
  await expect(panel).not.toContainText("Indice 2.");
  await page.reload();
  await expect(answer).toHaveValue("print(Bienvenue)");
  await expect(panel).toContainText("2 essais restants");
  await answer.fill("print('Bienvenue !')");
  await submit.click();
  await expect(panel).toContainText("Indice 2.");
  await expect(panel).not.toContainText("Voici une correction");
  await answer.fill("print('Bienvenue')");
  await submit.click();
  await expect(panel).toContainText("Bonne réponse");
  await next.click();
  await expect(panel.getByRole("radio")).toHaveCount(4);
  for (const index of [0, 2, 3]) {
    await panel.getByRole("radio").nth(index).check();
    await submit.click();
    await expect(panel).toContainText(
      index === 3
        ? "Voici une correction"
        : index === 0
          ? "Indice 1."
          : "Indice 2.",
    );
  }
  await expect(panel.getByRole("timer")).toBeVisible();
  await next.click();
  await expect(panel.getByRole("radio")).toHaveCount(0);
  await page.reload();
  await expect(panel.getByRole("timer")).toBeVisible();
  // The reading variant is reserved until the cooldown expires.
  await expect(panel).toContainText("Compléter le code");
  await expect(panel).toContainText("print(___)");
  await expect(panel).toContainText("les guillemets");
  await expect(
    panel.getByRole("link", { name: "Relire l’explication" }),
  ).toHaveAttribute("href", "#explanation");
  await page.setViewportSize({ width: 375, height: 800 });
  expect(await panel.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(
    true,
  );
});
async function completePythonBeginner(page: Page, difficulty: number) {
  const email = await createAccount(page);
  await page.getByRole("button", { name: "Python", exact: true }).click();
  for (let i = 0; i < 6; i++) {
    await expect(
      page.getByRole("heading", { name: profileQuestions[i].title }),
    ).toBeVisible();
    await page
      .getByRole("radio")
      .nth(profileQuestions[i].id === "difficulty" ? difficulty : 0)
      .check();
    await expect(page.locator(".storage-note [role=status]")).toHaveText(
      "Diagnostic enregistré sur votre compte.",
    );
    await page
      .getByRole("button", {
        name: i === 5 ? "Commencer au niveau 1" : "Continuer",
        exact: true,
      })
      .click();
  }
  await expect(page.locator(".summary-line strong")).toHaveText("Niveau 1");
  await expect(page.locator("main")).not.toContainText(/0\s*\/\s*20/);
  await expect(
    page.getByRole("heading", { name: "Correction du diagnostic" }),
  ).toHaveCount(0);
  await page.getByRole("link", { name: "Retour à mon espace" }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
  return email;
}

for (const [difficulty, [label, phrase]] of [
  ["Pas à pas", "une étiquette"],
  ["Standard", "nom_de_la_variable = objet"],
  ["En bref", "à l’entier 6"],
].entries()) {
  test(`Python lesson defaults to ${label}`, async ({ page }) => {
    test.setTimeout(100_000);
    await completePythonBeginner(page, difficulty);
    await unlockPrint(page);
    await page.goto("/dashboard/lessons");
    await page
      .getByRole("link", { name: "Donner un nom à une valeur", exact: true })
      .click();
    const article = page.getByRole("article", {
      name: "Donner un nom à une valeur",
    });
    await expect(article).toContainText(phrase);
    await expect(
      article.getByRole("group", { name: "Style d’explication" }),
    ).toHaveCount(0);
    await expect(article.locator("h3")).toHaveText([
      "Objectif et prérequis",
      "Explication",
      "Exemple guidé",
      "Entraînement guidé",
      "Exercice libre avec le tuteur",
      "Vérification libre",
      "Suite",
    ]);
    const draft = article.getByLabel("Votre code Python");
    await draft.fill("pages_lues = 12");
    await article.getByText("Voir la correction").click();
    await expect(draft).toHaveValue("pages_lues = 12");
    await expect(article.locator("details pre")).toContainText(
      "print(pages_lues)",
    );
    await article.getByRole("radio", { name: "livres", exact: true }).check();
    const quiz = article.getByRole("status", { name: "Réponse à la question" });
    await expect(quiz).toContainText("guillemets");
    await article.getByRole("radio", { name: "3", exact: true }).check();
    await expect(quiz).toContainText("Exact.");
    for (const width of [1440, 768, 390]) {
      await page.setViewportSize({ width, height: 900 });
      expect(
        await page.locator("body").evaluate((body) => body.scrollWidth),
      ).toBeLessThanOrEqual(width);
    }
    await page.reload();
    await expect(article).toContainText(phrase);
  });
}

test("Python tutor changes the hint after a distinct conversion error", async ({
  page,
}) => {
  test.setTimeout(140_000);
  await completePythonBeginner(page, 0);
  await unlockPrint(page, true);
  await page.goto("/dashboard/lessons?lesson=conversion");
  const code = page.getByRole("textbox", { name: "Votre code Python" });
  const hint = page.getByRole("button", { name: "Un indice", exact: true });
  const response = page.getByRole("status", { name: "Réponse du tuteur" });
  const verify = page.getByRole("button", { name: "Vérifier mon code" });
  async function ask() {
    const result = page.waitForResponse(
      (r) => r.url().endsWith("/lessons/tutor"),
      { timeout: 30000 },
    );
    await hint.click();
    const answer = await result;
    expect(answer.status()).toBe(200);
    const payload = await answer.json();
    await expect(response).toContainText(payload.question);
    return payload;
  }
  async function submit(source: string) {
    await expect(
      page.getByRole("region", { name: "Entraînement guidé" }),
    ).toContainText("3 essais restants");
    await code.fill(source);
    await expect(code).toHaveValue(source);
    await verify.click();
    await expect(
      page.getByRole("status", { name: "Résultat du code" }),
    ).toContainText("À compléter");
  }
  await submit("places=input()\nprint(places+2)");
  const first = await ask();
  expect(first.action).toBe("hint");
  expect(first.reason).toBe("missing_conversion");
  if (process.env.TEST_OLLAMA === "1") expect(first.outcome).toBe("generated");
  await response.getByText(/Sources du cours/).click();
  await expect(
    response.getByRole("link", { name: /Lire une réponse/ }),
  ).toHaveAttribute("href", /lesson=input#explanation/);
  await page.reload();
  await submit("places = input()\nprint(places + 2)");
  expect((await ask()).action).toBe("hint");
  await submit("places = input()\nprint(2 + places)");
  const second = await ask();
  expect(second.action).toBe("example");
  await expect(response).toContainText("trois billets");
  await expect(response).not.toContainText("int(input())");
  await page.setViewportSize({ width: 375, height: 820 });
  expect(
    await page.locator("body").evaluate((e) => e.scrollWidth),
  ).toBeLessThanOrEqual(375);
  await page.getByLabel("Votre question").fill("Comment trier une liste ?");
  await page.getByRole("button", { name: "Envoyer", exact: true }).click();
  await expect(response).toContainText("Hors du périmètre");
  await page
    .getByLabel("Votre question")
    .fill("Pourquoi int échoue pour 2.5 ?");
  await page.getByRole("button", { name: "Envoyer", exact: true }).click();
  await expect(response).toContainText("ValueError", { timeout: 25000 });
  await expect(code).toHaveValue("places = input()\nprint(2 + places)");
  await expect(page.locator(".chapter-progress").last()).toContainText("2/3");
});

test("Python tutor supports six lessons, revision and independent practice", async ({
  page,
}) => {
  test.setTimeout(200_000);
  await completePythonBeginner(page, 1);
  await unlockPrint(page, true);
  const ask = async (button: string) => {
    const result = page.waitForResponse(
      (r) => r.url().endsWith("/lessons/tutor"),
      { timeout: 30000 },
    );
    await page.getByRole("button", { name: button, exact: true }).click();
    const response = await result;
    expect(response.status()).toBe(200);
    const body = await response.json();
    await expect(
      page.getByRole("status", { name: "Réponse du tuteur" }),
    ).toContainText(body.question);
    return body;
  };
  await page.goto("/dashboard/lessons");
  await page
    .getByLabel("Votre question")
    .fill("Que fait le signe = en Python ?");
  expect((await ask("Envoyer")).sources[0].lesson).toBe("assignment");
  for (const lesson of [
    "assignment",
    "arithmetic",
    "strings",
    "input",
    "conversion",
    "print",
  ]) {
    await page.goto("/dashboard/lessons?lesson=" + lesson);
    const result = await ask("Reformuler");
    expect(result.sources.map((s: { lesson: string }) => s.lesson)).toContain(
      lesson,
    );
    await expect(page.locator(".lesson-practice")).toHaveCount(0);
  }
  const code = page.getByLabel("Votre code Python");
  async function check(text: string) {
    const result = page.waitForResponse(
      (r) =>
        r.url().endsWith("/lessons/progress") &&
        r.request().postDataJSON()?.submit,
    );
    await code.fill(text);
    await page.getByRole("button", { name: "Vérifier mon code" }).click();
    expect((await result).status()).toBe(200);
    await expect(page.getByText("Enregistré sur votre compte.")).toBeVisible();
  }
  await check("print(Bonjour)");
  expect((await ask("Un indice")).reason).toBe("missing_quotes");
  await check("print( Bonjour ) # autre présentation");
  await expect(page.locator(".lesson-practice")).toHaveCount(0);
  await check("print(BonJour)");
  await expect(page.locator(".lesson-step")).toContainText(
    "Deux programmes différents",
  );
  await expect(page.locator(".lesson-step a")).toHaveAttribute(
    "href",
    "#lesson-chat",
  );
  expect((await ask("Un indice")).action).toBe("example");
  const task = page.locator(".lesson-practice");
  const predict = async (answer: string) => {
    await task.locator("input").fill(answer);
    await task.getByRole("button").click();
  };
  await expect(task).toContainText("Lune");
  await predict("Lune");
  await expect(task).toContainText("Exact");
  await check("print('Bonjour')");
  await expect(task).toContainText("Bus 8");
  await expect(page.getByText("Leçon terminée", { exact: true })).toBeVisible();

  await predict("Bus");
  await expect(task).toContainText("incorrect");
  await page.reload();
  await expect(task).toContainText("Midi !");
  await page.setViewportSize({ width: 375, height: 820 });
  expect(
    await page.locator("body").evaluate((e) => e.scrollWidth),
  ).toBeLessThanOrEqual(375);
  await predict("Midi !");
  await expect(task).toContainText("Exact");
  await page.getByRole("radio").first().check();
  await expect(page.getByText("Leçon terminée", { exact: true })).toBeVisible();
  await page.reload();
  await expect(task).toContainText("Exact");
  await expect(code).toHaveValue("print('Bonjour')");
});

test("Python lessons check typed code and navigate the chapter", async ({
  page,
}) => {
  test.setTimeout(100_000);
  await completePythonBeginner(page, 1);
  await page.getByRole("link", { name: "Commencer les leçons" }).click();
  await page.getByRole("link", { name: /Commencer la leçon/ }).click();
  const article = page.getByRole("article");
  const code = article.getByRole("textbox", { name: "Votre code Python" });
  const result = article.getByRole("status", { name: "Résultat du code" });
  const quiz = article.getByRole("status", { name: "Réponse à la question" });
  const next = article.getByRole("link", { name: /Leçon suivante/ });

  async function submit(source: string, expected: string) {
    await code.fill(source);
    await expect(result).toBeEmpty();
    await article.getByRole("button", { name: "Vérifier mon code" }).click();
    await expect(result).toContainText(expected);
    await expect(code).toHaveValue(source);
  }

  for (const [index, step] of [
    {
      title: "Afficher un message",
      wrong: "print(Bonjour)",
      hint: "guillemets",
      right: "print( 'Bonjour' )",
      wrongChoice: "Salut",
      rightChoice: "Salut !",
    },
    {
      title: "Donner un nom à une valeur",
      wrong: 'pages_lues = 12\nprint("pages_lues")',
      hint: "guillemets",
      right: "pages_lues=12\nprint(pages_lues)",
      wrongChoice: "livres",
      rightChoice: "3",
    },
    {
      title: "Calculer avec des variables",
      wrong: "pages = 12\nprint(17)",
      hint: "addition",
      right: "pages = 12\nprint(5 + pages)",
      wrongChoice: "6",
      rightChoice: "4",
    },
  ].entries()) {
    await expect(
      article.getByRole("heading", { name: step.title }),
    ).toBeVisible();
    await expect(code).toHaveValue("");
    await expect(result).toBeEmpty();
    await expect(quiz).toBeEmpty();
    await expect(article.locator("details")).not.toHaveAttribute("open");
    if (index === 0) {
      await submit("", "Écrivez une instruction");
      await submit("print('Bonjour'", "Erreur de syntaxe");
      await submit("print('Bonjour')\nprint(1)", "Réponse non évaluée");
    }
    if (index === 1) await submit("pages_lues = 12", "À compléter");
    await submit(step.wrong, step.hint);
    await submit(step.right, "Réponse correcte");
    await article.getByText("Voir la correction").click();
    const correction = await article.locator("details pre").innerText();
    await submit(correction, "Réponse correcte");
    await article
      .getByRole("radio", { name: step.wrongChoice, exact: true })
      .check();
    await expect(quiz).not.toBeEmpty();
    await expect(quiz).not.toContainText("Exact.");
    await article
      .getByRole("radio", { name: step.rightChoice, exact: true })
      .check();
    await expect(quiz).toContainText("Exact.");
    await expect(result).toContainText("Réponse correcte");
    if (index === 0) {
      await expect(next).toHaveCount(0);
      await unlockPrint(page);
    } else {
      await expect(next).toHaveCount(0);
      await finishCurrent(page, index === 1 ? "assignment" : "arithmetic");
    }
    await expect(
      article.getByText("Leçon terminée", { exact: true }),
    ).toBeVisible();
    await expect(page.locator(".chapter-progress").first()).toContainText(
      `${index + 1}/3`,
    );
    await page.setViewportSize({ width: 375, height: 812 });
    expect(
      await page.locator("body").evaluate((body) => body.scrollWidth),
    ).toBeLessThanOrEqual(375);
    if (index < 2) await next.click();
  }
  await expect(next).toHaveCount(0);
  await article.getByRole("link", { name: "Leçon précédente" }).click();
  await expect(
    article.getByRole("heading", { name: "Donner un nom à une valeur" }),
  ).toBeVisible();
  await next.click();
  await article.getByRole("link", { name: /Chapitre suivant/ }).click();
  await expect(article).toContainText("Texte et interaction, leçon 1 sur 3");
  await article.getByRole("link", { name: "Leçon précédente" }).click();
  await expect(article).toContainText("Calculer avec des variables");
  await page
    .getByRole("link", { name: "Tableau de bord", exact: true })
    .click();
  await expect(page).toHaveURL(/\/dashboard$/);
  await expect(page.locator(".chapter-progress").first()).toContainText(
    "3/3 leçons terminées",
  );
  const resume = page.getByRole("link", {
    name: "Continuer mon apprentissage",
  });
  await expect(resume).toHaveAttribute("href", /lesson=strings/);
  await resume.click();
  const second = page.locator(".chapter-progress").last();
  const draft = article.getByRole("textbox", { name: "Votre code Python" });
  await expect(second).toContainText("0/3");
  for (const [i, step] of [
    {
      title: "Assembler du texte",
      wrong: 'ville="Rabat"\nprint("Cap sur"+ville)',
      hint: "espace",
      right: "ville = 'Rabat'\nprint('Cap sur ' + ville)",
      wrongChoice: "Bus 4",
      rightChoice: "Bus4",
    },
    {
      title: "Lire une réponse avec input",
      wrong: 'prenom="Salma"\nprint("Bonjour "+prenom)',
      hint: "input()",
      right: 'prenom=input()\nprint("Bonjour "+prenom)',
      wrongChoice: "8",
      rightChoice: "71",
    },
    {
      title: "Convertir une saisie en entier",
      wrong: "places=input()\nprint(places+2)",
      hint: "int",
      right: "places=input()\nprint(2+int(places))",
      wrongChoice: "123",
      rightChoice: "15",
    },
  ].entries()) {
    await expect(
      article.getByRole("heading", { name: step.title }),
    ).toBeVisible();
    await expect(draft).toHaveValue("");
    if (i === 1) {
      await article.getByLabel("Ville à essayer").fill("Oujda");
      await expect(article.locator(".lesson-output")).toContainText(
        "Cap sur Oujda",
      );
    }
    if (i === 2) {
      const sample = article.getByLabel("Nombre de voyageurs à essayer");
      await sample.fill("sept");
      await expect(article.locator(".lesson-output")).toContainText(
        "ValueError",
      );
      await sample.fill("19");
      await expect(article.locator(".lesson-output code")).toHaveText("20");
    }
    await draft.fill(step.wrong);
    await article.getByRole("button", { name: "Vérifier mon code" }).click();
    await expect(result).toContainText(step.hint);
    await expect(article.locator("#exercise")).toBeInViewport();
    await article
      .getByRole("radio", { name: step.wrongChoice, exact: true })
      .check();
    await expect(quiz).not.toBeEmpty();
    await expect(quiz).not.toContainText("Exact.");
    await expect(second).toContainText(`${i}/3`);
    if (i === 1) {
      await page
        .getByRole("link", { name: "Tableau de bord", exact: true })
        .click();
      await expect(resume).toHaveAttribute("href", /lesson=input#quiz/);
      await resume.click();
      await expect(draft).toHaveValue(step.wrong);
      await expect(
        article.getByRole("radio", { name: "8", exact: true }),
      ).toBeChecked();
    }
    await draft.fill(step.right);
    await article.getByRole("button", { name: "Vérifier mon code" }).click();
    await expect(result).toContainText("Réponse correcte");
    await expect(second).toContainText(`${i}/3`);
    await article
      .getByRole("radio", { name: step.rightChoice, exact: true })
      .check();
    await expect(quiz).toContainText("Exact.");
    await finishCurrent(page, ["strings", "input", "conversion"][i]);
    await expect(second).toContainText(`${i + 1}/3`);
    expect(
      await page.locator("body").evaluate((body) => body.scrollWidth),
    ).toBeLessThanOrEqual(375);
    if (i < 2) await next.click();
  }
  await article
    .getByRole("link", { name: "Retour au tableau de bord" })
    .click();
  await expect(
    page.getByRole("link", { name: "Revoir les chapitres" }),
  ).toBeVisible();
  await expect(page.getByText("3/3 leçons terminées")).toHaveCount(2);
});

test("Python lesson resumes a saved draft after sign-in and isolates accounts", async ({
  page,
  browser,
}) => {
  test.setTimeout(120_000);
  const email = await completePythonBeginner(page, 1);
  await unlockPrint(page);
  const resume = page.getByRole("link", {
    name: "Continuer mon apprentissage",
  });
  const count = page.locator(".chapter-progress").first();
  const status = page.locator(".lesson-save");
  const code = page.getByRole("textbox", { name: "Votre code Python" });
  const quiz = page.getByRole("radio", { name: "3", exact: true });
  const verify = page.getByRole("button", { name: "Vérifier mon code" });
  const home = page.getByRole("link", { name: "Tableau de bord", exact: true });
  await page.goto("/dashboard/lessons?lesson=assignment");
  await quiz.check();
  await expect(status).toContainText("Enregistré sur votre compte");
  await expect(count).toContainText("1/3");
  await code.fill("pages_lues = 12");
  await code.press("ArrowLeft");
  await home.click();
  await expect(resume).toHaveAttribute(
    "href",
    "/dashboard/lessons?lesson=assignment#exercise",
  );
  await page.locator(".account-menu summary").click();
  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  await page.locator("#email").fill(email);
  await page.locator("#password").fill("test-only-123");
  await page.getByRole("button", { name: "Se connecter", exact: true }).click();
  await resume.click();
  await expect(code).toHaveValue("pages_lues = 12");
  await expect(code).toBeInViewport();
  await expect(code).toHaveJSProperty("selectionStart", 14);
  await expect(quiz).toBeChecked();
  await verify.click();
  await expect(page.getByText("À compléter", { exact: true })).toBeVisible();
  await expect(count).toContainText("1/3");
  await code.fill("pages_lues = 12\nprint(pages_lues)");
  await verify.click();
  await expect(
    page.getByText("Réponse correcte", { exact: true }),
  ).toBeVisible();
  await expect(count).toContainText("1/3");
  await finishCurrent(page, "assignment");
  await expect(count).toContainText("2/3");
  await page.reload();
  await expect(status).toContainText("Leçon terminée");
  await expect(
    page.getByText("Réponse correcte", { exact: true }),
  ).toBeVisible();
  await code.fill("# essai");
  await home.click();
  await expect(count).toContainText("2/3");
  await expect(resume).toHaveAttribute("href", /lesson=arithmetic/);
  const other = await browser.newPage();
  try {
    await completePythonBeginner(other, 0);
    await expect(other.locator(".chapter-progress").first()).toContainText(
      "0/3",
    );
    await other.goto("/dashboard/lessons?lesson=assignment");
    await expect(other).toHaveURL(/lesson=print/);
    await expect(
      other.getByRole("textbox", { name: "Votre code Python" }),
    ).toHaveValue("");
    await expect(other.getByRole("radio", { checked: true })).toHaveCount(0);
  } finally {
    await other.close();
  }
});

test("Python lesson retries a failed save before reporting completion", async ({
  page,
}) => {
  test.setTimeout(90000);
  await completePythonBeginner(page, 1);
  await page.goto("/dashboard/lessons?lesson=print");
  const status = page.locator(".lesson-save");
  const count = page.locator(".chapter-progress").first();
  const code = page.getByRole("textbox", { name: "Votre code Python" });
  await code.fill("print('Bonjour')");
  await page.getByRole("button", { name: "Vérifier mon code" }).click();
  await expect(
    page.getByText("Réponse correcte", { exact: true }),
  ).toBeVisible();
  await expect(count).toContainText("0/3");
  await page.route(
    "**/dashboard/lessons/progress",
    (route) => route.fulfill({ status: 503 }),
    { times: 1 },
  );
  await page.getByRole("radio", { name: "Salut !", exact: true }).check();
  await expect(status).toContainText("Échec de l’enregistrement");
  await expect(count).toContainText("0/3");
  await expect(code).toHaveValue("print('Bonjour')");
  await page.getByRole("button", { name: "Réessayer", exact: true }).click();
  await expect(status).toContainText("Enregistré sur votre compte");
  await expect(count).toContainText("0/3");
  await unlockPrint(page);
  await expect(count).toContainText("1/3");
  await expect(status).toContainText("Leçon terminée");
  await page.getByRole("link", { name: /Leçon suivante/ }).click();
  await expect(code).toHaveValue("");
  await code.fill("pages_lues = 11");
  await expect(status).toContainText("Enregistré sur votre compte.");
  await page.reload();
  await expect(code).toHaveValue("pages_lues = 11");
  await expect(count).toContainText("1/3");
});

test("Python beginner keeps level one after signing in again", async ({
  page,
}) => {
  test.setTimeout(100_000);
  const email = await completePythonBeginner(page, 0);
  await unlockPrint(page);
  await page.goto("/dashboard/settings");
  const automatic = page.getByRole("switch", { name: "Suivre le diagnostic" });
  const options = page.getByRole("group", { name: "Style d’explication" });
  await expect(automatic).toBeChecked();
  await expect(options).toHaveCount(0);
  await expect(
    page.getByText(/Vos leçons utilisent le style « Pas à pas »/),
  ).toBeVisible();
  await automatic.press("Space");
  await expect(automatic).not.toBeChecked();
  await expect(
    options.getByRole("button", { name: "Pas à pas", pressed: true }),
  ).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  for (const name of ["Standard", "Pas à pas", "En bref"]) {
    await options.getByRole("button", { name }).click();
    await expect(
      options.getByRole("button", { name, pressed: true }),
    ).toBeVisible();
  }
  expect(
    await page.locator("body").evaluate((body) => body.scrollWidth),
  ).toBeLessThanOrEqual(390);
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/dashboard/lessons?lesson=assignment");
  await expect(page.getByRole("article")).toContainText("à l’entier 6");
  await page.locator(".account-menu summary").click();
  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await expect(page).toHaveURL(/\/sign-in$/);
  await page.locator("#email").fill(email);
  await page.locator("#password").fill("test-only-123");
  await page.getByRole("button", { name: "Se connecter", exact: true }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
  await expect(
    page.getByRole("heading", { name: "Votre diagnostic Python" }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Exercices", exact: true }),
  ).toHaveCount(0);
  await expect(page.locator("main")).not.toContainText(/0\s*\/\s*20/);
  await page.getByRole("link", { name: "Ouvrir le défi" }).click();
  await page.getByRole("button", { name: "Marquer comme terminé" }).click();
  await expect(
    page.getByRole("button", { name: "Terminé aujourd’hui" }),
  ).toBeDisabled();
  await page.goto("/dashboard/profile");
  await expect(
    page.getByText("Python · Niveau 1 · Dispense du test technique"),
  ).toBeVisible();
  await expect(page.locator("main")).not.toContainText(/0\s*\/\s*20/);
  await page.getByRole("link", { name: "Retour au tableau de bord" }).click();
  const lessons = page.getByRole("region", { name: "Leçons" });
  const lessonsNav = page
    .getByRole("banner")
    .getByRole("link", { name: "Leçons", exact: true });
  await expect(lessonsNav).toHaveAttribute("href", "/dashboard/lessons");
  await expect(lessons.getByText("1/3 leçon terminée")).toHaveCount(1);
  await expect(lessons.getByText("0/3 leçons terminées")).toHaveCount(1);
  await expect(
    lessons.getByRole("link", { name: "Continuer mon apprentissage" }),
  ).toHaveAttribute("href", /lesson=assignment/);
  await expect(page.locator(".activity-panel + section")).toHaveAccessibleName(
    "Leçons",
  );
  await lessonsNav.click();
  await expect(page).toHaveURL(/\/dashboard\/lessons$/);
  await expect(
    page.getByRole("heading", {
      name: "Introduction à la programmation avec Python",
    }),
  ).toBeVisible();
  await expect(page.getByRole("heading", { name: "Conseils" })).toBeVisible();
  await expect(page.getByLabel("Votre question")).toBeVisible();
  await page
    .getByRole("link", { name: "Donner un nom à une valeur", exact: true })
    .click();
  await expect(page.getByRole("article")).toContainText("à l’entier 6");
  await page.goto("/dashboard/settings");
  await expect(automatic).not.toBeChecked();
  await automatic.click();
  await expect(automatic).toBeChecked();
  await expect(options).toHaveCount(0);
  await page.goto("/dashboard/lessons?lesson=assignment");
  await expect(page.getByRole("article")).toContainText("une étiquette");
  await page.getByRole("link", { name: "Introduction", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Pourquoi commencer avec Python ?" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", {
      name: "Qu’est-ce que la programmation orientée objet ?",
    }),
  ).toBeVisible();
  for (const width of [1440, 1024, 768, 390]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(
      page.getByRole("navigation", { name: "Sommaire du niveau" }),
    ).toBeVisible();
    expect(
      await page.locator("body").evaluate((body) => body.scrollWidth),
    ).toBeLessThanOrEqual(width);
  }
  await page
    .getByRole("link", { name: "Tableau de bord", exact: true })
    .click();
  await expect(lessons).toBeVisible();
  await page.goto("/dashboard/settings");
  await page.getByRole("switch", { name: "Mode sombre" }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.setViewportSize({ width: 1920, height: 1000 });
  await page.goto("/dashboard/lessons");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(
    page.getByRole("heading", {
      name: "Introduction à la programmation avec Python",
    }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Introduction", exact: true }),
  ).toHaveAttribute("aria-current", "page");
  await page.reload();
  await expect(
    page.getByRole("heading", {
      name: "Introduction à la programmation avec Python",
    }),
  ).toBeVisible();
  await lessonsNav.click();
  await expect(page).toHaveURL(/\/dashboard\/lessons$/);
  expect(
    await page
      .locator(".lessons-page")
      .evaluate((main) => main.getBoundingClientRect().left),
  ).toBeLessThanOrEqual(80);
});
test("Python keeps five common answers when experience changes", async ({
  page,
}) => {
  test.setTimeout(120_000);
  await createAccount(page);
  await page.getByRole("button", { name: "Python", exact: true }).click();
  for (let i = 0; i < 16; i++) {
    await expect(
      page.getByText(`Question ${i + 1} sur 16`, { exact: true }),
    ).toBeVisible();
    await page
      .getByRole("radio")
      .nth(i === 1 ? 2 : 0)
      .check();
    await expect(page.locator(".storage-note [role=status]")).toHaveText(
      "Diagnostic enregistré sur votre compte.",
    );
    if (i === 11)
      await expect(page.locator("h1")).toHaveText(
        "Que produit list(range(3)) ?",
      );
    await page
      .getByRole("button", {
        name: i === 15 ? "Vérifier mes réponses" : "Continuer",
        exact: true,
      })
      .click();
  }
  await page
    .getByRole("button", { name: "Modifier la réponse 2", exact: true })
    .click();
  await page.getByRole("radio").nth(3).check();
  for (let i = 2; i < 12; i++) {
    await expect(
      page.getByText(`Question ${i} sur 16`, { exact: true }),
    ).toBeVisible();
    if (i >= 7) await expect(page.getByRole("radio").first()).toBeChecked();
    await page.getByRole("button", { name: "Continuer", exact: true }).click();
  }
  await expect(page.locator(".question-code")).toContainText("b = a");
  await expect(page.locator("input:checked")).toHaveCount(0);
  await page.reload();
  await expect(page.locator(".question-code")).toContainText("b = a");
  await expect(page.locator("input:checked")).toHaveCount(0);
});

async function completePythonPlacement(page: Page, score: number, style = 0) {
  await createAccount(page);
  await page.getByRole("button", { name: "Python", exact: true }).click();
  const correct = [
    ...diagnosticBanks.python.slice(0, 5).map((q) => q.correct!),
    1,
    0,
    2,
    1,
    0,
  ];
  for (let i = 0; i < 16; i++) {
    await expect(
      page.getByText(`Question ${i + 1} sur 16`, { exact: true }),
    ).toBeVisible();
    const radios = page.getByRole("radio");
    const answer = i < 6 ? (i === 1 ? 3 : i === 4 ? style : 0) : correct[i - 6];
    await (i >= 6 + score / 2 ? radios.last() : radios.nth(answer)).check();
    await expect(page.locator(".storage-note [role=status]")).toHaveText(
      "Diagnostic enregistré sur votre compte.",
    );
    await page
      .getByRole("button", {
        name: i === 15 ? "Vérifier mes réponses" : "Continuer",
        exact: true,
      })
      .click();
  }
  await page
    .getByRole("button", { name: "Terminer le diagnostic", exact: true })
    .click();
  await expect(page.locator(".summary-line strong")).toHaveText(
    `${score} / 20`,
  );
  await page.getByRole("link", { name: "Retour à mon espace" }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
}

test("advanced Python preserves a retry and enforces the diagnostic and lesson order", async ({
  page,
}) => {
  test.setTimeout(120_000);
  await completePythonPlacement(page, 16);
  await expect(page.locator("#lessons-title")).toContainText("Niveau 3");
  await page.getByRole("link", { name: "Commencer les leçons" }).click();
  await expect(page.locator(".lesson-locked")).toHaveCount(8);
  await page.getByRole("link", { name: "Épreuve de fin de parcours" }).click();
  await expect(page.getByText(/Validez toutes les leçons/)).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Commencer le test" }),
  ).toHaveCount(0);
  const training = page.waitForRequest((req) =>
    req.url().endsWith("/lessons/training"),
  );
  await page.goto("/dashboard/lessons?lesson=modules");
  await expect(page).toHaveURL(/lesson=parameters/);
  const headers = {
    "X-Lesson-Owner": (await training).headers()["x-lesson-owner"],
  };
  for (const lesson of ["modules", "print"]) {
    const result = await page.request.post("/dashboard/lessons/training", {
      headers,
      data: { lesson },
    });
    expect(result.status()).toBe(403);
  }
  const panel = page.locator("#exercise");
  await panel.getByRole("button", { name: "Utiliser le modèle" }).click();
  const editor = panel.getByLabel("Votre programme");
  const code = await editor.inputValue();
  expect(code).toContain("cout(8, ___)");
  await editor.fill(code.replace("___", "4"));
  const submit = panel.getByRole("button", { name: "Vérifier ma réponse" });
  await submit.click();
  await expect(panel).toContainText("2 essais restants");
  await expect(panel).not.toContainText("cout(8, 3)");
  await page.goto("/dashboard");
  await page.getByRole("link", { name: "Continuer mon apprentissage" }).click();
  await expect(page).toHaveURL(/lesson=parameters#exercise/);
  await expect(editor).toHaveValue(code.replace("___", "4"));
  await editor.fill(code.replace("___", "3"));
  await submit.click();
  await expect(panel).toContainText("Bonne réponse !");
  await page.setViewportSize({ width: 375, height: 812 });
  await expect
    .poll(() => page.evaluate(() => document.documentElement.scrollWidth))
    .toBeLessThanOrEqual(375);
});

for (const [score, level] of [
  [0, 1],
  [6, 1],
  [8, 2],
  [10, 2],
  [14, 2],
  [16, 3],
]) {
  test(`Python placement: ${score}/20 gives level ${level}`, async ({
    page,
  }) => {
    test.setTimeout(90_000);
    await completePythonPlacement(page, score);
    await page.goto("/dashboard/profile");
    await expect(
      page.getByText(`Python · ${score} / 20 · Niveau ${level}`),
    ).toBeVisible();
  });
}

test("interactive lesson", async ({ page }) => {
  await page.goto("/");
  await page
    .getByRole("button", { name: "Un indice, s’il vous plaît" })
    .click();
  await expect(
    page.getByText("Le comptage commence à 0.", { exact: false }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Voir le résultat" }).click();
  await expect(page.getByText("0, 1, puis 2.")).toBeVisible();
  await page
    .getByRole("link", { name: "Préparer mon parcours" })
    .first()
    .click();
  await expect(page).toHaveURL(/sign-up/);
});
test("auth registers, persists a profile, and signs out", async ({ page }) => {
  await page.goto("/sign-up");
  await page
    .getByRole("button", { name: "Créer mon compte", exact: true })
    .click();
  await expect(page.getByText("Indiquez votre prénom.")).toBeVisible();
  await expect(page.locator("#name")).toBeFocused();
  await page.locator("#name").fill("Test");
  const accountEmail = "e2e-" + Date.now() + "@example.invalid";
  await page.locator("#email").fill(accountEmail);
  await page.locator("#password").fill("test-only-123");
  await page.getByRole("button", { name: "Afficher le mot de passe" }).click();
  await expect(page.locator("#password")).toHaveAttribute("type", "text");
  await page
    .getByRole("button", { name: "Créer mon compte", exact: true })
    .click();
  await expect(page).toHaveURL(/\/onboarding$/);
  await expect(
    page.getByRole("button", { name: "Python", exact: true }),
  ).toBeVisible();
  await page.goto("/dashboard");
  await expect(
    page.getByRole("heading", { name: "Votre espace d’apprentissage" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Calendrier d’activité" }),
  ).toBeVisible();
  await expect(page.locator(".calendar-parts rect")).toHaveCount(365);
  await page.getByRole("link", { name: "AgenticTutor, accueil" }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
  await page.goto("/");
  await expect(page.getByRole("link", { name: "Mon espace" })).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Se connecter", exact: true }),
  ).toHaveCount(0);
  await page.goto("/dashboard");

  expect(await page.evaluate(() => JSON.stringify(localStorage))).not.toContain(
    "test-only-123",
  );
  const menu = page.locator(".account-menu summary");
  await menu.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("link", { name: "Paramètres" })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(menu).toBeFocused();
  await menu.click();
  await page.getByRole("link", { name: "Paramètres" }).click();
  await expect(page.getByRole("heading", { name: "Paramètres" })).toBeVisible();
  const theme = page.getByRole("switch", { name: "Mode sombre" });
  await theme.click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.reload();
  await expect(theme).toBeChecked();
  await theme.click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await menu.click();
  await page.getByRole("link", { name: "Mon profil" }).click();
  await expect(page.getByText(accountEmail)).toBeVisible();
  await page.locator("#profile-name").fill("Profile edited");
  await page
    .getByRole("button", { name: "Enregistrer le profil", exact: true })
    .click();
  await expect(page.getByRole("status")).toHaveText("Profil enregistré.");
  await page.reload();
  await expect(page.locator("#profile-name")).toHaveValue("Profile edited");
  expect(
    (await page.context().cookies())
      .filter((c) => c.name.startsWith("sb-"))
      .every((c) => c.httpOnly),
  ).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Mon profil" })).toBeVisible();
  await menu.click();
  await page
    .getByRole("button", { name: "Se déconnecter", exact: true })
    .click();
  await expect(page).toHaveURL(/\/sign-in$/);
  await page.goto("/dashboard");
  await expect(page).toHaveURL(/\/sign-in$/);
  for (const route of [
    "/dashboard/lessons",
    "/dashboard/profile",
    "/dashboard/settings",
    "/onboarding",
  ]) {
    await page.goto(route);
    await expect(page).toHaveURL(/\/sign-in$/);
  }
  await page.goto("/sign-in");
  await page.getByRole("button", { name: "Se connecter", exact: true }).click();
  await expect(page.locator("#email")).toHaveAttribute("aria-invalid", "true");
  await page.locator("#email").fill("test@example.com");
  await page.locator("#password").fill("test-only-123");
  await page.getByRole("button", { name: "Se connecter", exact: true }).click();
  await expect(page.getByRole("status")).toContainText("Connexion impossible");
  await expect(page).toHaveURL(/\/sign-in$/);
  await page.locator("#email").fill(accountEmail);
  await page.getByRole("button", { name: "Se connecter", exact: true }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
  await page.goto("/reset-password");
  await page.locator("#recovery-field").fill("must-not-change-123");
  await page.getByRole("button", { name: "Enregistrer", exact: true }).click();
  await expect(page.getByRole("status")).toContainText(
    "lien n’est plus valide",
  );
  await page.goto("/dashboard");
  await menu.click();
  await page
    .getByRole("button", { name: "Se déconnecter", exact: true })
    .click();
  await page.goto("/forgot-password");
  await page.locator("#recovery-field").fill(accountEmail);
  await page.getByRole("button", { name: "Recevoir un lien" }).click();
  await expect(page.getByRole("status")).toContainText(
    "un e-mail vous a été envoyé",
  );
  let messageId = "";
  const mailpit =
    process.env.PLAYWRIGHT_MAILPIT_URL || "http://127.0.0.1:58424";
  const authUrl = process.env.SUPABASE_URL || "http://127.0.0.1:58421";
  await expect
    .poll(async () => {
      const result = await (
        await page.request.get(mailpit + "/api/v1/messages")
      ).json();
      const message = result.messages.find(
        (m: { ID: string; To: { Address: string }[] }) =>
          m.To.some((t) => t.Address === accountEmail),
      );
      messageId = message?.ID || "";
      return Boolean(messageId);
    })
    .toBeTruthy();
  const mail = await (
    await page.request.get(mailpit + "/api/v1/message/" + messageId)
  ).json();
  const links = Array.from(String(mail.HTML).matchAll(/href="([^"]+)"/g), (m) =>
    m[1].replaceAll("&amp;", "&"),
  );
  const recoveryLink = links.find((link) =>
    link.startsWith(authUrl + "/auth/v1/verify"),
  );
  expect(Boolean(recoveryLink)).toBeTruthy();
  await page.goto(recoveryLink!);
  await expect(page).toHaveURL(/\/reset-password$/);
  await page.locator("#recovery-field").fill("new-test-password-123");
  await page.getByRole("button", { name: "Enregistrer", exact: true }).click();
  await expect(page.getByRole("status")).toContainText("Mot de passe modifié");
  await page.goto("/sign-in");
  await page.locator("#email").fill(accountEmail);
  await page.locator("#password").fill("new-test-password-123");
  await page.getByRole("button", { name: "Se connecter", exact: true }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
});
test("language diagnostic persists, reviews, scores and resets", async ({
  page,
}) => {
  test.setTimeout(90_000);
  await createAccount(page);
  await expect(page.locator(".storage-note [role=status]")).toHaveText(
    "Vos réponses seront enregistrées sur votre compte.",
  );
  await page.getByRole("button", { name: "JavaScript", exact: true }).click();
  await page.getByRole("button", { name: "Continuer", exact: true }).click();
  await expect(page.locator(".form-error")).toContainText("Choisissez");
  // A transport failure must release the busy state and roll back the optimistic selection.
  await page.route("**/onboarding", (route) => route.abort(), { times: 1 });
  await page.getByRole("radio").first().click();
  await expect(page.locator(".storage-note [role=status]")).toHaveText(
    "Modification non enregistrée.",
  );
  await expect(page.getByRole("radio").first()).not.toBeChecked();
  await page.getByRole("radio").first().check();
  await page.getByRole("button", { name: "Continuer", exact: true }).click();
  await page.getByText("Question 2 sur 16", { exact: true }).waitFor();
  await page.goto("/dashboard");
  await page.locator(".account-menu summary").click();
  await page.getByRole("link", { name: "Mon diagnostic" }).click();
  await expect(
    page.getByText("Question 2 sur 16", { exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Précédent", exact: true }).click();
  await expect(page.getByRole("radio").first()).toBeChecked();
  for (let i = 0; i < 16; i++) {
    await page.getByRole("radio").last().check();
    await expect(page.locator(".storage-note [role=status]")).toHaveText(
      "Diagnostic enregistré sur votre compte.",
    );
    await page
      .getByRole("button", {
        name: i === 15 ? "Vérifier mes réponses" : "Continuer",
        exact: true,
      })
      .click();
    if (i < 15)
      await expect(
        page.getByText(`Question ${i + 2} sur 16`, { exact: true }),
      ).toBeVisible();
  }
  await expect(page.locator(".review-list li")).toHaveCount(16);
  await page
    .getByRole("button", { name: "Modifier la réponse 7", exact: true })
    .click();
  await page.getByRole("radio").first().check();
  await page
    .getByRole("button", { name: "Revenir au récapitulatif", exact: true })
    .click();
  await page
    .getByRole("button", { name: "Terminer le diagnostic", exact: true })
    .click();
  await expect(page.locator(".summary-line strong")).toHaveText("2 / 20");
  const correction = page.getByRole("region", {
    name: "Correction du diagnostic",
  });
  await expect(correction.getByRole("listitem")).toHaveCount(10);
  await expect(
    correction.getByText("Bonne réponse", { exact: true }),
  ).toHaveCount(1);
  await expect(
    correction.getByText("Réponse incorrecte", { exact: true }),
  ).toHaveCount(9);
  await expect(correction.getByText(/Réponse attendue/)).toHaveCount(9);
  await expect(
    page.getByRole("button", { name: /Modifier|Revoir mes réponses/ }),
  ).toHaveCount(0);
  await page.reload();
  await expect(correction.getByRole("listitem")).toHaveCount(10);
  await page.goto("/dashboard/profile");
  await expect(page.locator("#profile-language")).toHaveValue("javascript");
  await expect(page.getByText("JavaScript · 2 / 20")).toBeVisible();
  await page.goto("/dashboard/exercises");
  await expect(page.getByLabel("Style d’explication")).toHaveValue("image");
  await page
    .locator(".practice-sheet summary")
    .filter({ hasText: /^Lire un indice$/ })
    .click();
  await expect(
    page.getByText("Repérez l’opération effectuée en premier."),
  ).toBeVisible();
  await page.getByText("Comparer avec la correction").click();
  await page.getByLabel("Style d’explication").selectOption("brief");
  await expect(
    page.getByText("La multiplication précède l’addition."),
  ).toBeVisible();
  await page.getByLabel("Exercice en JavaScript").selectOption("9");
  await expect(
    page.getByText("Lire une transformation", { exact: true }).last(),
  ).toBeVisible();
  await page.getByRole("link", { name: "Retour au tableau de bord" }).click();
  const title = await page.locator(".daily-challenge p").innerText();
  await page.getByRole("link", { name: "Ouvrir le défi" }).click();
  await expect(page.locator(".practice-sheet h3")).toHaveText(title);
  const exercisePicker = page.getByLabel("Exercice en JavaScript");
  const otherIndex = (Number(await exercisePicker.inputValue()) + 1) % 10;
  await exercisePicker.selectOption(String(otherIndex));
  await page.getByRole("link", { name: "Retour au tableau de bord" }).click();
  await page.getByRole("link", { name: "Ouvrir le défi" }).click();
  await expect(page.locator(".practice-sheet h3")).toHaveText(title);
  await page.getByRole("button", { name: "Marquer comme terminé" }).click();
  await page.reload();
  await expect(
    page.getByRole("button", { name: "Terminé aujourd’hui" }),
  ).toBeDisabled();
  await page.getByRole("link", { name: "Retour au tableau de bord" }).click();
  await expect(page.locator(".stat-strip dd").last()).toHaveText("1");
  await expect(
    page.getByRole("link", { name: "Revoir le défi terminé" }),
  ).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  await page.locator(".account-menu summary").click();
  await page.getByRole("link", { name: "Mon diagnostic" }).click();
  await expect(page.locator(".summary-line strong")).toHaveText("2 / 20");
  await page
    .getByRole("button", { name: "Recommencer le diagnostic", exact: true })
    .click();
  await expect(
    page.getByRole("heading", {
      name: "Quel langage souhaitez-vous apprendre ?",
    }),
  ).toBeVisible();
});

test("corrupt storage recovers", async ({ page }) => {
  await createAccount(page);
  await page.goto("/");
  await page.evaluate(() =>
    localStorage.setItem("agentictutor.onboarding.v2", "{broken"),
  );
  await page.goto("/onboarding");
  await expect(
    page.getByRole("heading", {
      name: "Quel langage souhaitez-vous apprendre ?",
    }),
  ).toBeVisible();
});

test("blocked storage keeps flow usable", async ({ page }) => {
  await createAccount(page);
  await page.addInitScript(() => {
    Storage.prototype.setItem = () => {
      throw Error("blocked");
    };
    Storage.prototype.getItem = () => {
      throw Error("blocked");
    };
  });
  await page.goto("/onboarding");
  await expect(page.getByRole("status")).toContainText("compte");
  await page.getByRole("button", { name: "Python", exact: true }).click();
  await page.getByRole("radio").first().check();
  await page.getByRole("button", { name: "Continuer", exact: true }).click();
  await expect(
    page.getByText("Question 2 sur 16", { exact: true }),
  ).toBeVisible();
});

test("responsive routes", async ({ page }) => {
  for (const width of [375, 768, 1280, 1920]) {
    await page.setViewportSize({ width, height: 900 });
    for (const route of [
      "/",
      "/sign-in",
      "/sign-up",
      "/onboarding",
      "/dashboard",
    ]) {
      await page.goto(route);
      await page.locator("h1").waitFor();
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBeTruthy();
    }
  }
});
test("keyboard focus and reduced motion", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const route of ["/", "/dashboard"]) {
    await page.goto(route);
    await page.keyboard.press("Tab");
    await expect(
      page.getByRole("link", { name: "Aller au contenu" }),
    ).toBeFocused();
    await page.keyboard.press("Tab");
    expect(
      await page
        .locator(":focus")
        .evaluate((el) => getComputedStyle(el).outlineStyle),
    ).not.toBe("none");
    expect(
      await page
        .locator("html")
        .evaluate((el) => getComputedStyle(el).scrollBehavior),
    ).toBe("auto");
  }
});
test("all ten language banks finish with a score out of twenty", async ({
  page,
}) => {
  await createAccount(page);
  test.setTimeout(180_000);
  for (const [index, language] of [
    "Python",
    "C",
    "C++",
    "C#",
    "Java",
    "HTML",
    "CSS",
    "JavaScript",
    "Go",
    "Rust",
  ].entries()) {
    await page.goto("/onboarding");
    await expect(page.locator(".storage-note [role=status]")).toContainText(
      "compte",
    );
    if (index > 0)
      await page
        .getByRole("button", { name: "Recommencer le diagnostic" })
        .click();
    const choice = page.getByRole("button", { name: language, exact: true });
    await expect(choice).toBeVisible();
    await choice.click();
    for (let i = 0; i < 16; i++) {
      const options = page.getByRole("radio");
      await (
        language !== "Python" && i === 1 ? options.first() : options.last()
      ).check();
      await expect(page.locator(".storage-note [role=status]")).toHaveText(
        "Diagnostic enregistré sur votre compte.",
      );
      await page
        .getByRole("button", {
          name: i === 15 ? "Vérifier mes réponses" : "Continuer",
          exact: true,
        })
        .click();
      if (i < 15)
        await expect(
          page.getByText(`Question ${i + 2} sur 16`, { exact: true }),
        ).toBeVisible();
    }
    await page
      .getByRole("button", { name: "Terminer le diagnostic", exact: true })
      .click();
    await expect(page.locator(".summary-line strong")).toHaveText("0 / 20");
    await expect(page.locator(".summary-line")).toContainText(language);
    await expect(
      page
        .getByRole("region", { name: "Correction du diagnostic" })
        .getByText("Réponse incorrecte", { exact: true }),
    ).toHaveCount(10);
    if (language !== "Python") {
      await expect(page.locator(".summary-line")).not.toContainText(
        "Niveau de départ",
      );
    }
  }
});
test("changing language clears answers only after confirmation", async ({
  page,
}) => {
  await createAccount(page);
  await page.goto("/onboarding");
  await page.getByRole("button", { name: "Rust", exact: true }).click();
  await page.getByRole("radio").first().check();
  page.once("dialog", (d) => d.dismiss());
  await page
    .getByRole("button", { name: "Changer de langage", exact: true })
    .click();
  await expect(page.getByRole("radio").first()).toBeChecked();
  page.once("dialog", (d) => d.accept());
  await page
    .getByRole("button", { name: "Changer de langage", exact: true })
    .click();
  await page.getByRole("button", { name: "HTML", exact: true }).click();
  await expect(page.getByRole("radio").first()).not.toBeChecked();
});

test("language menus support mouse and keyboard", async ({ page }) => {
  await page.goto("/");
  const hero = page.locator("#lesson-language");
  const worked = page.locator("#worked-language");
  await hero.click();
  await expect(hero).toHaveAttribute("aria-expanded", "true");
  await page
    .locator("#lesson-language-menu")
    .getByText("JavaScript", { exact: true })
    .click();
  await expect(page.locator(".lesson pre")).toContainText("console.log(n)");
  await expect(worked).toContainText("Python");
  await worked.focus();
  await page.keyboard.press("Enter");
  await expect(
    page.locator("#worked-language-menu").getByLabel("Python", { exact: true }),
  ).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(worked).toBeFocused();
  await expect(worked).toHaveAttribute("aria-expanded", "false");
  await worked.click();
  await page
    .locator("#worked-language-menu")
    .getByText("CSS", { exact: true })
    .click();
  await expect(page.locator("#exemple .example-output strong")).toHaveText("3");
  await page.setViewportSize({ width: 375, height: 900 });
  await hero.click();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  await page.locator("h1").click();
  await expect(hero).toHaveAttribute("aria-expanded", "false");
});

test("perfect result is twenty and old drafts remain untouched", async ({
  page,
}) => {
  test.setTimeout(90_000);
  await createAccount(page);
  await page.goto("/");
  await page.evaluate(() => {
    localStorage.setItem("agentictutor.onboarding.v1", "legacy-draft");
    localStorage.setItem("agentictutor.onboarding.v2", "legacy-v2");
  });
  await page.goto("/onboarding");
  await page.getByRole("button", { name: "Python", exact: true }).click();
  const answers = [
    ...profileQuestions.map((q) => (q.id === "experience" ? 2 : 0)),
    ...diagnosticBanks.python.map((q) => q.correct!),
  ];
  for (let i = 0; i < 16; i++) {
    await page.getByRole("radio").nth(answers[i]).check();
    await expect(page.locator(".storage-note [role=status]")).toHaveText(
      "Diagnostic enregistré sur votre compte.",
    );
    await page
      .getByRole("button", {
        name: i === 15 ? "Vérifier mes réponses" : "Continuer",
        exact: true,
      })
      .click();
    if (i < 15)
      await expect(
        page.getByText(`Question ${i + 2} sur 16`, { exact: true }),
      ).toBeVisible();
  }
  await page
    .getByRole("button", { name: "Terminer le diagnostic", exact: true })
    .click();
  await expect(page.locator(".summary-line strong")).toHaveText("20 / 20");
  expect(
    await page.evaluate(() =>
      localStorage.getItem("agentictutor.onboarding.v1"),
    ),
  ).toBe("legacy-draft");
  expect(
    await page.evaluate(() =>
      localStorage.getItem("agentictutor.onboarding.v2"),
    ),
  ).toBe("legacy-v2");
});
test("each bank has ten valid independent scored questions", () => {
  for (const bank of Object.values(diagnosticBanks)) {
    expect(bank).toHaveLength(10);
    expect(new Set(bank.map((q) => q.id)).size).toBe(10);
    for (const q of bank) {
      expect(q.correct).toBeGreaterThanOrEqual(0);
      expect(q.correct).toBeLessThan(q.options.length - 1);
      expect(new Set(q.options).size).toBe(q.options.length);
    }
  }
});

test("smooth scrolling respects reduced motion and anchor navigation", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  await expect(page.locator("html")).toHaveClass(/lenis/);
  await page.locator("#lesson-language").click();
  const menu = page.locator("#lesson-language-menu .language-menu-list");
  await menu.hover();
  await page.mouse.wheel(0, 400);
  await expect
    .poll(() => menu.evaluate((el) => el.scrollTop))
    .toBeGreaterThan(0);
  await page.keyboard.press("Escape");
  await page.getByRole("link", { name: "Découvrir l’approche" }).click();
  await expect
    .poll(
      () =>
        page
          .locator("#approche")
          .evaluate((el) => Math.abs(el.getBoundingClientRect().top)),
      { timeout: 5000 },
    )
    .toBeLessThan(5);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(page.locator("html")).not.toHaveClass(/lenis/);
  await expect(page.locator("html")).toHaveCSS("scroll-behavior", "auto");
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await expect(page.locator("html")).toHaveClass(/lenis/);
});

test("expired recovery link offers a new link", async ({ page }) => {
  await page.goto("/#error=access_denied&error_code=otp_expired");
  await expect(page).toHaveURL(/\/forgot-password\?error=invalid_link/);
  await expect(page.getByRole("status")).toContainText("invalide ou expiré");
  await expect(
    page.getByRole("button", { name: "Recevoir un lien" }),
  ).toBeVisible();
});

test("Google sign-in starts the OAuth redirect", async ({ page }) => {
  await page.route("https://accounts.google.com/**", (route) =>
    route.fulfill({ status: 200, body: "Google sign-in" }),
  );
  await page.goto("/sign-in");
  await page.getByRole("button", { name: "Continuer avec Google" }).click();
  await expect(page).toHaveURL(new RegExp("^https://accounts[.]google[.]com/"));
});

test("Python mastery tracks fresh answers and an optional prerequisite", async ({
  page,
}) => {
  test.setTimeout(90000);
  await completePythonBeginner(page, 1);
  const panel = page.locator("#mastery");
  const first = panel.locator(".mastery-row").first();
  const suggestion = panel.locator(".mastery-next a");
  await expect(panel.getByText("Non évaluée", { exact: true })).toHaveCount(6);
  await suggestion.click();
  await expect(page).toHaveURL(/lesson=print/);
  const code = page.getByLabel("Votre code Python");
  const estimate = page.locator(".lesson-estimate");
  const check = page.getByRole("button", { name: "Vérifier mon code" });
  await code.fill("print(Bonjour)");
  await check.click();
  await expect(estimate).toContainText("15 %");
  await code.fill("print( Bonjour )");
  await check.click();
  await expect(page.getByText("Enregistré sur votre compte.")).toBeVisible();
  await expect(estimate).toContainText("1 question distincte");
  await code.fill("print('Bonjour')");
  await check.click();
  await expect(page.locator(".lesson-practice")).toContainText("Bus 8");
  await page.getByRole("radio").first().check();
  await expect(estimate).toContainText("2 questions distinctes");
  await page.getByText("Voir mon bilan").click();
  await expect(first).toContainText("À retravailler");
  await first.locator("summary").click();
  await expect(first).toContainText("1 sur 2");
  await expect(first.locator("time")).toBeVisible();
  await expect(suggestion).toHaveAttribute("href", /lesson=print#exercise/);
  await expect(
    page.getByRole("link", { name: "Continuer mon apprentissage" }),
  ).toHaveAttribute("href", /lesson=print/);
  await suggestion.click();
  await page.locator(".lesson-practice input").fill("Bus 8");
  await page
    .locator(".lesson-practice")
    .getByRole("button", { name: "Vérifier ma réponse" })
    .click();
  await expect(estimate).toContainText("3 questions distinctes");
  await page.getByText("Voir mon bilan").click();
  await page.reload();
  await expect(first).toContainText("3 questions");
  await expect(suggestion).toHaveAttribute("href", /lesson=print/);
  await first.locator("summary").click();
  await expect(first).toContainText("2 sur 3");
  await expect(first).toContainText("lecture de code");
  const evolution = first.getByRole("list", {
    name: "Évolution de la maîtrise",
  });
  await expect(evolution.getByRole("listitem")).toContainText([
    "15 %",
    "41 %",
    "83 %",
  ]);
  await expect(first).not.toContainText("programmes distincts");
  await panel.getByText("Mes séances (1)").click();
  await expect(
    panel.getByText("5 réponses envoyées", { exact: false }),
  ).toBeVisible();
  for (const width of [1366, 375]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(panel).toBeVisible();
    expect(
      await page.locator("body").evaluate((e) => e.scrollWidth),
    ).toBeLessThanOrEqual(width);
    if (process.env.CAPTURE_MASTERY)
      await panel.screenshot({
        path: "test-results/mastery-" + width + ".png",
      });
  }
});

test("Python orchestration explains a prerequisite and keeps the student in control", async ({
  page,
}) => {
  await completePythonBeginner(page, 1);
  await unlockPrint(page, true);
  const path = "/dashboard/lessons?lesson=conversion";
  await page.goto(path);
  const code = page.getByLabel("Votre code Python");
  const step = page.getByRole("complementary", { name: "Étape proposée" });
  const link = step.getByRole("link");
  async function check(program: string) {
    await code.fill(program);
    await page.getByRole("button", { name: "Vérifier mon code" }).click();
    await expect(step).toBeVisible();
  }
  const original = "places = 5\nprint(places + 2)";
  await check(original);
  await expect(link).toHaveAttribute(
    "href",
    "/dashboard/lessons?lesson=input#explanation",
  );
  for (const width of [1366, 375]) {
    await page.setViewportSize({ width, height: 860 });
    expect(
      await page.locator("body").evaluate((e) => e.scrollWidth),
    ).toBeLessThanOrEqual(width);
    if (process.env.CAPTURE_STEPS)
      await step.screenshot({ path: "test-results/step-" + width + ".png" });
  }
  await step.getByRole("button", { name: "Masquer la suggestion" }).click();
  await expect(step).toHaveCount(0);
  await page.reload();
  await link.click();
  await expect(page).toHaveURL(/lesson=input#explanation/);
  await page.goto(path);
  await expect(code).toHaveValue(original);
  await check("places = input()\nprint(places + 2)");
  await expect(link).toHaveAttribute("href", "#lesson-chat");
  await check("places = input()\nprint(places + 2)\nprint(9)");
  await expect(link).toHaveAttribute("href", "#exercise");
  await page.goto("/dashboard/lessons?lesson=print");
  await check('print("Bonjour")');
  await expect(link).toHaveAttribute("href", "#quiz");
  await link.click();
  await page.getByRole("radio").first().check();
  await expect(link).toHaveAttribute("href", "/dashboard#mastery");
});

test("Local latency across the Python journey", async ({ page, baseURL }) => {
  test.skip(
    process.env.PERF_LOCAL !== "1" || baseURL !== "http://127.0.0.1:3000",
  );
  test.setTimeout(180_000);
  const samples = new Map<string, number[]>();
  function record(key: string, value: number) {
    if (!samples.has(key)) samples.set(key, []);
    samples.get(key)!.push(value);
  }
  await completePythonBeginner(page, 1);
  await unlockPrint(page, true);
  for (const path of [
    "/",
    "/dashboard",
    "/dashboard/exercises",
    "/dashboard/lessons?lesson=conversion",
  ]) {
    for (let i = 0; i <= 10; i++) {
      const response = await page.goto(path);
      expect(response?.status()).toBe(200);
      expect(new URL(page.url()).pathname).toBe(path.split("?")[0]);
      const [ttfb, load] = await page.evaluate(() => {
        const nav = performance.getEntriesByType(
          "navigation",
        )[0] as PerformanceNavigationTiming;
        return [nav.responseStart, nav.loadEventEnd];
      });
      if (i) {
        record(path + " TTFB", ttfb);
        record(path + " load", load);
      }
    }
  }
  const code = page.getByLabel("Votre code Python");
  for (let i = 0; i < 10; i++) {
    await code.fill("places=input()\nprint(places+2)" + " ".repeat(i));
    const saved = page.waitForResponse(
      (r) =>
        r.url().endsWith("/lessons/progress") &&
        r.request().postDataJSON()?.submit,
    );
    await page.getByRole("button", { name: "Vérifier mon code" }).click();
    const result = await saved;
    expect(result.ok()).toBeTruthy();
    expect((await result.json()).feedback.reason).toBe("missing_conversion");
    record("PUT check", result.request().timing().responseEnd);
  }
  for (let i = 0; i < 4; i++) {
    const reply = page.waitForResponse((r) =>
      r.url().endsWith("/lessons/tutor"),
    );
    await page.getByRole("button", { name: "Un indice", exact: true }).click();
    const result = await reply;
    expect(result.ok()).toBeTruthy();
    const payload = await result.json();
    console.log(
      "Tutor",
      i,
      payload.outcome,
      Math.round(result.request().timing().responseEnd),
    );
    expect(["generated", "rejected"]).toContain(payload.outcome);
  }
  for (const [key, values] of samples) {
    values.sort((a, b) => a - b);
    expect(values[0]).toBeGreaterThan(0);
    console.log(
      key,
      "median / max (ms)",
      Math.round((values[4] + values[5]) / 2),
      Math.round(values[9]),
    );
  }
});

test("adaptive training recommends validation after eight independent answers", async ({
  page,
}) => {
  test.setTimeout(140_000);
  await completePythonBeginner(page, 1);
  await page.goto("/dashboard/lessons?lesson=print");
  const panel = page.getByRole("region", { name: "Entraînement guidé" });
  const validation = panel.getByRole("button", {
    name: "Commencer l’épreuve",
  });
  const answers = perfectTraining;
  for (const [i, answer] of answers.entries()) {
    await expect(panel).toContainText("3 essais restants");
    await expect(validation).toHaveCount(0);
    await expect(panel.getByRole("heading", { level: 4 })).toContainText(
      i < 2 ? "Facile" : i < 4 ? "Intermédiaire" : "Difficile",
    );
    if (typeof answer === "number")
      await panel.getByRole("radio").nth(answer).check();
    else await panel.getByRole("textbox").fill(answer);
    await panel.getByRole("button", { name: "Vérifier ma réponse" }).click();
    await expect(panel).toContainText("Bonne réponse");
    if (i < 7)
      await panel
        .getByRole("button", { name: "Continuer l’entraînement" })
        .click();
  }
  await expect(panel).toContainText("8 exercices terminés");
  await expect(panel).toContainText("6 formats");
  await expect(validation).toBeVisible();
  await page.reload();
  await validation.click();
  const exam = page.getByRole("region", { name: "Épreuve de validation" });
  await page.setViewportSize({ width: 375, height: 812 });
  for (const [i, answer] of perfectExam.entries()) {
    if (i === 2) await page.reload();
    await expect(exam).toContainText(`Question ${i + 1} sur 5`);
    await expect(page.getByLabel("Votre question")).toHaveCount(0);
    await expect(
      page.getByRole("link", { name: /Leçon suivante/ }),
    ).toHaveCount(0);
    if (typeof answer === "number")
      await exam.getByRole("radio").nth(answer).check();
    else await exam.getByRole("textbox").fill(answer);
    await exam.getByRole("button", { name: "Enregistrer ma réponse" }).click();
    if (i < 4) await expect(exam).toContainText(`Question ${i + 2} sur 5`);
  }
  await expect(panel).toContainText("Épreuve réussie · 5/5 (100 %)");
  await page.getByRole("link", { name: /Leçon suivante/ }).click();
  await expect(page).toHaveURL(/lesson=assignment/);
  await page.goto("/dashboard");
  await expect(page.getByText(/8\/8 au premier essai/)).toContainText("100 %");
  await expect(
    page.getByRole("link", { name: "Continuer mon apprentissage" }),
  ).toHaveAttribute("href", /lesson=assignment/);
});
const perfectTraining = [
  'print("Bienvenue")',
  1,
  "2 < 5",
  "Réussi",
  'print("C\'est prêt.")',
  `print('Salle 2 : "La mer"')`,
  `print('Il dit "oui".')`,
  2,
];
const perfectExam = [
  1,
  "Rang  6",
  "009",
  'print("En ligne")',
  `print('Bouton "Retour"')`,
];

// Prepare prerequisites through the same authenticated endpoints as the page.
async function prepareTraining(page: Page) {
  const loading = page.waitForResponse(
    (r) => r.url().endsWith("/lessons/training") && r.ok(),
  );
  await page.goto("/dashboard/lessons?lesson=print");
  const response = await loading;
  const headers = {
    "X-Lesson-Owner": response.request().headers()["x-lesson-owner"],
  };
  const training = async (data: object) => {
    const result = await page.request.post("/dashboard/lessons/training", {
      headers,
      data,
    });
    expect(result.status()).toBe(200);
    return result.json();
  };
  let current = await response.json();
  for (const answer of perfectTraining) {
    const { item, version, sequence } = current;
    await training({
      submission: { item: item.id, version, sequence, answer },
    });
    current = await training({});
  }
  return { headers, training, sequence: current.sequence };
}

async function unlockPrint(page: Page, throughInput = false) {
  const { headers, training, sequence: start } = await prepareTraining(page);
  let current = await training({ start });
  for (const answer of perfectExam) {
    const { exam, version, sequence } = current;
    current = await training({
      submission: { item: exam.question.id, version, sequence, answer },
    });
  }
  expect(current.exam.score).toBe(5);
  if (throughInput) {
    for (const lesson of ["assignment", "arithmetic", "strings", "input"])
      await passLesson(page, lesson, headers);
  }
  await page.reload();
}
// Synthetic answers for the deterministic first-try path. Only used by Playwright.
const examples: Record<string, (number | string)[]> = {
  assignment: [
    "billets = 1\nprint(billets)",
    1,
    "23",
    "=",
    "crayons_jour = 50\ncrayons_jour = 47\nprint(crayons_jour)",
    "fichiers_jour = 52\nfichiers_jour = 49\nprint(fichiers_jour)",
    "sacs_jour = 42\nsacs_jour = 39\nprint(sacs_jour)",
    3,
    3,
    "202",
    "203",
    "dossiers = 204\nprint(dossiers)",
    "badges_jour = 208\nbadges_jour = 205\nprint(badges_jour)",
  ],
  arithmetic: [
    "arbres = 11\nprint(arbres + 5)",
    2,
    "40",
    "+",
    "jetons_jour = 57\njetons_jour = jetons_jour + 7\nprint(jetons_jour)",
    "places_jour = 59\nplaces_jour = places_jour + 5\nprint(places_jour)",
    "sieges_jour = 49\nsieges_jour = sieges_jour + 7\nprint(sieges_jour)",
    0,
    0,
    "220",
    "pistes",
    "lampes = 214\nprint(lampes + 6)",
    "tables_jour = 215\ntables_jour = tables_jour + 9\nprint(tables_jour)",
  ],
  strings: [
    "ville = 'Fès'\nprint('Cap sur ' + ville)",
    3,
    "Merci Yasmine",
    "+",
    "ville = 'Tétouan'\nprint('Billet · N°67 · Bienvenue à ' + ville + ' !')",
    "atelier = 'dessin'\nprint('Billet · N°69 · Atelier de ' + atelier + ' !')",
    "titre = 'Horizon'\nprint('Billet · N°59 · Livre : ' + titre + ' !')",
    1,
    1,
    "Examen de géographie",
    "parc",
    "client = 'Anas'\nprint('Votre tour, ' + client)",
    "gare = 'Kénitra'\nprint('Billet · Arrivée à ' + gare + ' !')",
  ],
  input: [
    "couleur = input()\nprint('Code ' + couleur)",
    0,
    "Salut Lina",
    "input()",
    "ville = input()\nprint('Billet · N°77 · Cap sur ' + ville + ' !')",
    "animal = input()\nprint('Billet · N°79 · Voici un ' + animal + ' !')",
    "mois = input()\nprint('Billet · N°69 · Départ en ' + mois + ' !')",
    2,
    2,
    "Piste Verte",
    "+",
    "auteur = input()\nprint('Signé ' + auteur)",
    "region = input()\nprint('Billet · Route du ' + region + ' !')",
  ],
  conversion: [
    "perles = int(input())\nprint(perles + 5)",
    1,
    "70",
    "int",
    "bouteilles_jour = int(input())\nprint(bouteilles_jour + 7)",
    "livres_jour = int(input())\nprint(livres_jour + 5)",
    "billets_jour = int(input())\nprint(billets_jour + 7)",
    3,
    3,
    "250",
    "input()",
    "pistes = int(input())\nprint(pistes + 6)",
    "lampes_jour = int(input())\nprint(lampes_jour + 9)",
  ],
};

async function passLesson(
  page: Page,
  lesson: string,
  headers: Record<string, string>,
) {
  const turn = async (data: object = {}) => {
    const response = await page.request.post("/dashboard/lessons/training", {
      headers,
      data: { lesson, ...data },
    });
    expect(response.status()).toBe(200);
    return response.json();
  };
  let state = await turn();
  for (const [i, answer] of examples[lesson].entries()) {
    if (i === 8) state = await turn({ start: state.sequence });
    const { item, exam, sequence, version } = state;
    const task = exam.question ?? item;
    expect(task.id).toMatch(new RegExp("^" + lesson + "-"));
    state = await turn({
      submission: { item: task.id, version, sequence, answer },
    });
    if (i < 8) {
      expect(state.item.correct).toBe(true);
      if (i < 7) state = await turn();
    }
  }
  expect(state.exam.score).toBe(5);
}

async function finishCurrent(page: Page, lesson: string) {
  const result = page.waitForResponse(
    (r) => r.url().endsWith("/lessons/training") && r.ok(),
  );
  await page.reload();
  const owner = (await result).request().headers()["x-lesson-owner"];
  await passLesson(page, lesson, { "X-Lesson-Owner": owner });
  await page.reload();
}

test("strict assessment requires remediation before a second series", async ({
  page,
}) => {
  test.setTimeout(120000);
  await completePythonBeginner(page, 1);
  const { headers, training, sequence: start } = await prepareTraining(page);
  const next = page.getByRole("link", { name: /Leçon suivante/ });
  const examPanel = page.getByRole("region", { name: "Épreuve de validation" });
  const panel = page.getByRole("region", { name: "Entraînement guidé" });
  const begin = page.getByRole("button", { name: "Commencer l’épreuve" });
  let current = await training({ start });
  const hint = await page.request.post("/dashboard/lessons/tutor", {
    headers,
    data: { lesson: "print", action: "hint", revision: 1 },
  });
  expect(hint.status()).toBe(403);
  for (const answer of [0, "Rang 6", ...perfectExam.slice(2)]) {
    const { exam, version, sequence } = current;
    expect(exam.score).toBeUndefined();
    current = await training({
      submission: { item: exam.question.id, version, sequence, answer },
    });
  }
  await page.goto("/dashboard/lessons?lesson=conversion");
  await expect(page).toHaveURL(/lesson=print/);
  await expect(panel).toContainText("Épreuve à reprendre · 3/5 (60 %)");
  await expect(next).toHaveCount(0);
  await expect(begin).toHaveCount(0);
  const skip = await page.request.put("/dashboard/lessons/progress", {
    headers,
    data: {
      lesson: "assignment",
      revision: 1,
      checked: true,
      caret: 0,
      answer: 1,
      section: "quiz",
      code: "pages_lues=12\nprint(pages_lues)",
    },
  });
  expect(skip.status()).toBe(403);
  for (const answer of ["Soleil", 'print("Cap Ouest.")']) {
    await panel.getByRole("textbox").fill(answer);
    await panel.getByRole("button", { name: "Vérifier ma réponse" }).click();
    await expect(panel).toContainText("Bonne réponse");
    if (answer === "Soleil") {
      await expect(begin).toHaveCount(0);
      await panel
        .getByRole("button", { name: "Continuer l’entraînement" })
        .click();
      await expect(panel).toContainText("Cap Ouest.");
    }
  }
  await begin.click();
  await expect(examPanel).toContainText("Sable");
  for (const [i, answer] of [
    0,
    "Zone  5",
    "016",
    'print("Hors ligne")',
    `print('Menu "Options"')`,
  ].entries()) {
    await expect(examPanel).toContainText(`Question ${i + 1} sur 5`);
    if (typeof answer === "number")
      await examPanel.getByRole("radio").nth(answer).check();
    else await examPanel.getByRole("textbox").fill(answer);
    await examPanel
      .getByRole("button", { name: "Enregistrer ma réponse" })
      .click();
  }
  await expect(panel).toContainText("Épreuve réussie · 4/5 (80 %)");
  await expect(next).toBeVisible();
});

test("level one validates every program lesson through the interface", async ({
  page,
}) => {
  test.setTimeout(200000);
  await completePythonBeginner(page, 1);
  await unlockPrint(page);
  const training = page.getByRole("region", { name: "Entraînement guidé" });
  const exam = page.getByRole("region", { name: "Épreuve de validation" });
  const next = page.getByRole("link", {
    name: /Leçon suivante|Chapitre suivant/,
  });
  for (const [lesson, answers] of Object.entries(examples)) {
    await next.click();
    await expect(page).toHaveURL(new RegExp("lesson=" + lesson));
    await expect(next).toHaveCount(0);
    for (const [i, answer] of answers.entries()) {
      if (i === 8)
        await training
          .getByRole("button", { name: "Commencer l’épreuve" })
          .click();
      if (i === 10 && lesson === "input") await page.reload();
      const region = i < 8 ? training : exam;
      await expect(region).toContainText(
        i < 8 ? "3 essais restants" : `Question ${i - 7} sur 5`,
      );
      if (typeof answer === "number")
        await region.getByRole("radio").nth(answer).check();
      else await region.getByRole("textbox").fill(answer);
      await region
        .getByRole("button", {
          name: i < 8 ? "Vérifier ma réponse" : "Enregistrer ma réponse",
        })
        .click();
      if (i < 8) {
        await expect(training).toContainText("Bonne réponse");
        if (i < 7)
          await training
            .getByRole("button", { name: "Continuer l’entraînement" })
            .click();
      }
    }
    await expect(training).toContainText("Épreuve réussie · 5/5 (100 %)");
  }
  await expect(training).toContainText("six leçons du niveau 1");
  await page.goto("/dashboard");
  await expect(page.getByText("3/3 leçons terminées")).toHaveCount(2);
  await expect(page.getByText(/8\/8 au premier essai/)).toHaveCount(6);
  await takeLevelTest(page, 1);
});

test("intermediate Python validates nine lessons", async ({ page }) => {
  await validateStructuredCourse(page, 2);
});
test("advanced Python validates nine lessons with fresh assessments", async ({
  page,
}) => {
  await validateStructuredCourse(page, 3);
});

async function validateStructuredCourse(page: Page, level: 2 | 3) {
  test.setTimeout(200000);
  await completePythonPlacement(page, level === 2 ? 10 : 20);
  await page.goto(
    "/dashboard/lessons?lesson=" + (level === 2 ? "compare" : "parameters"),
  );
  const panel = page.locator("#exercise");
  const next = page.getByRole("link", {
    name: /Leçon suivante|Chapitre suivant/,
  });
  const lessons =
    level === 2
      ? ([
          [
            "compare",
            ">=",
            "11",
            "60",
            "==",
            ["n < 54", "n <= 54"],
            "<=",
            "51",
            "68",
            "84",
            "<",
            ["!=", "=="],
            "<",
          ],
          [
            "branches",
            "else",
            "11",
            "34",
            "elif",
            ["n > 54", "n >= 54"],
            ">=",
            "144",
            "128",
            "78",
            ">",
            ["if p >", "elif p >"],
            "<",
          ],
          [
            "logic",
            "and",
            "13",
            "31",
            "or",
            ["bool", "not"],
            "not",
            "96",
            "68",
            "162",
            "not",
            ["and", "or"],
            "not",
          ],
          [
            "forloop",
            "12",
            "13",
            "33",
            "3",
            ["-2", "-1"],
            "-1",
            "48",
            "65",
            "84",
            "-2",
            [", 3):", ", 1):"],
            "-1",
          ],
          [
            "whileloop",
            "<",
            "13",
            "30",
            "-=",
            ["continue", "break"],
            "break",
            "51",
            "68",
            "81",
            "break",
            ["x = 1", "x -= 1"],
            "break",
          ],
          [
            "accumulate",
            "+=",
            "13",
            "33",
            "1",
            ["+=", "*="],
            "*=",
            "96",
            "67",
            "85",
            "*=",
            ["+= k", "+= 1"],
            "*=",
          ],
          [
            "lists",
            "1",
            "10",
            "30",
            "append",
            ["1:2", "1:3"],
            "3",
            "51",
            "65",
            "84",
            "2",
            ["extend", "append"],
            "1",
          ],
          [
            "dicts",
            '"jour"',
            "10",
            "33",
            "get",
            ["+=", "*="],
            "*=",
            "96",
            "68",
            "162",
            "+=",
            ["pop", "get"],
            "-=",
          ],
          [
            "comprehension",
            "*",
            "20",
            "30",
            "if",
            ["x > 54", "x >= 54"],
            ">=",
            "52",
            "65",
            "84",
            ">",
            ["if not", "if"],
            "!=",
          ],
        ] as const)
      : ([
          // lesson, first edit, quiz, read, fragment, debug, hard edit, quiz, then 5 assessment answers
          [
            "parameters",
            "3",
            "30",
            "34",
            "4",
            ["retrait=54", "total=54"],
            "total",
            "45",
            "61",
            "162",
            "prix",
            ["port=1", "port=3"],
            "base=67",
          ],
          [
            "returns",
            "return",
            "20",
            "62",
            "ajouter",
            ["return x\n    return x", "return 58\n    return x"],
            "60",
            "52",
            "192",
            "164",
            "return",
            ["= cout\n", "= cout(93)\n"],
            "return n + 4",
          ],
          [
            "scope",
            "x",
            "14",
            "30",
            "valeur",
            ["x + 1", "x + bonus"],
            "bonus",
            "52",
            "67",
            "243",
            "taux",
            ["print(bilan())", "print(cout)"],
            "return base + 3",
          ],
          [
            "classes",
            "__init__",
            "10",
            "31",
            "self.numero",
            ["* cote", "* self.cote"],
            "self.cote",
            "2304",
            "65",
            "162",
            "self.prix",
            ["population = population", "self.population = population"],
            "return self.largeur * 2",
          ],
          [
            "objects",
            "b",
            "14",
            "33",
            "+=",
            ["Panier(1)", "a"],
            "a",
            "49",
            "67",
            "162",
            "s",
            ["+=", "-="],
            "d.valeur += 1",
          ],
          [
            "inheritance",
            "Base",
            "10",
            "27",
            "montant",
            ["self.total()", "super().total()"],
            "super()",
            "52",
            "64",
            "82",
            "super()",
            ["gains", "gain"],
            "super().net()",
          ],
          [
            "exceptions",
            "ValueError",
            "10",
            "33",
            "else",
            ["else:", "finally:"],
            "finally",
            "52",
            "65",
            "81",
            "finally",
            ["finally:", "else:"],
            "except ZeroDivisionError",
          ],
          [
            "files",
            '"r"',
            "10",
            "31",
            "readline",
            ['"w"', '"a"'],
            '"a"',
            "487",
            "128",
            "82",
            "'a'",
            ["read()", "readline()"],
            "flux.read()",
          ],
          [
            "modules",
            "math",
            "10",
            "33",
            "outils",
            ["math.isqrt", "racine"],
            "racine",
            "96",
            "65",
            "162",
            "entier",
            ["math.isqrt", "calcul.isqrt"],
            "isqrt as r",
          ],
        ] as const);
  for (const [
    id,
    first,
    quiz,
    read,
    fragment,
    fix,
    hard,
    last,
    q,
    r,
    c,
    d,
    w,
  ] of lessons) {
    await expect(page).toHaveURL(new RegExp("lesson=" + id));
    await expect(next).toHaveCount(0);
    const answers = [
      first,
      quiz,
      read,
      fragment,
      fix,
      hard,
      id === "returns" ? "50" : hard,
      last,
      q,
      r,
      c,
      d,
      w,
    ] as const;
    for (const [i, answer] of answers.entries()) {
      if (i === 8)
        await panel
          .getByRole("button", { name: "Commencer l’épreuve" })
          .click();
      if (i === 10 && id === "files") await page.reload();
      await expect(panel).toContainText(
        i < 8 ? "3 essais restants" : `Question ${i - 7} sur 5`,
      );
      if (typeof answer !== "string") {
        const code = await panel.locator(".lesson-question-code").innerText();
        await panel
          .getByRole("textbox")
          .fill(code.replace(answer[0], answer[1]));
      } else if ([1, 7, 8].includes(i)) {
        await panel.getByRole("radio", { name: answer, exact: true }).check();
      } else if ([0, 5, 6, 12].includes(i)) {
        const code = await panel.locator(".lesson-question-code").innerText();
        await panel.getByRole("textbox").fill(code.replace("___", answer));
      } else await panel.getByRole("textbox").fill(answer);
      await panel
        .getByRole("button", {
          name: i < 8 ? "Vérifier ma réponse" : "Enregistrer ma réponse",
        })
        .click();
      if (i < 8) {
        await expect(panel).toContainText("Bonne réponse !");
        if (i < 7)
          await panel
            .getByRole("button", { name: "Continuer l’entraînement" })
            .click();
      }
    }
    await expect(panel).toContainText("Épreuve réussie · 5/5 (100 %)");
    if (id !== "modules" && id !== "comprehension") await next.click();
  }
  await expect(panel).toContainText("neuf leçons du niveau " + level);
  await page.goto("/dashboard");
  await expect(page.getByText("3/3 leçons terminées")).toHaveCount(3);
  await expect(page.getByText(/8\/8 au premier essai/)).toHaveCount(9);
  await takeLevelTest(page, level);
}

async function takeLevelTest(page: Page, level: number) {
  const answers = [
    [
      "Quai 12",
      "13",
      "29",
      "B-15",
      "160",
      "19",
      "billets",
      "*",
      "input",
      "int",
    ],
    ["False", "12", "True", "24", "19", "37", "1", "get", "if", "=="],
    [
      "11",
      "15",
      "3",
      "31",
      "19",
      "34",
      "ValueError",
      "readline",
      "m",
      "return",
    ],
  ][level - 1];
  await page
    .getByRole("link", {
      name: level === 3 ? "Épreuve de fin de parcours" : "Test de passage",
      exact: true,
    })
    .click();
  await page.getByRole("button", { name: "Commencer le test" }).click();
  for (const [i, answer] of answers.entries()) {
    await expect(
      page.getByRole("heading", { name: `Question ${i + 1} sur 10` }),
    ).toBeVisible();
    if (i === 3) await page.reload();
    await page.locator(".level-test textarea").fill(answer);
    await page
      .getByRole("button", {
        name: i === 9 ? "Terminer le test" : "Enregistrer et continuer",
      })
      .click();
  }
  await expect(page.getByText("Résultat · 10/10")).toBeVisible();
  if (level === 3) {
    await page.getByRole("link", { name: "Revoir mes résultats" }).click();
    await expect(page.locator("#lessons-title")).toContainText(
      "Parcours validé",
    );
  } else {
    await page
      .getByRole("link", { name: "Ouvrir le niveau " + (level + 1) })
      .click();
    await expect(page.locator(".lessons-bar")).toContainText(
      "niveau " + (level + 1),
    );
    await page.goto("/dashboard/profile");
    await expect(
      page.getByText("Niveau " + (level + 1), { exact: true }),
    ).toBeVisible();
  }
}

for (const [level, slug, question] of [
  [2, "compare", "Comment comparer une valeur au seuil ?"],
  [3, "parameters", "Comment choisir les arguments de la fonction ?"],
] as const) {
  test("Ollama tutor level " + level, async ({ page }) => {
    test.setTimeout(90000);
    await completePythonPlacement(
      page,
      level === 2 ? 10 : 20,
      level === 3 ? 1 : 0,
    );
    await page.goto("/dashboard/lessons?lesson=" + slug);
    const input = page.locator("#tutor-message");
    const panel = page.locator(".lesson-chat");
    await input.fill(question);
    const response = page.waitForResponse((r) =>
      r.url().endsWith("/lessons/tutor"),
    );
    await panel.getByRole("button", { name: "Envoyer" }).click();
    const reply = await response;
    expect(reply.status()).toBe(200);
    const data = await reply.json();
    expect(data.sources[0].lesson).toBe(slug);
    expect(data.question).not.toBe(question);
    await expect(panel).toContainText(data.question);
    await expect(panel).toContainText(
      data.outcome === "generated"
        ? "Question proposée par l’IA locale"
        : "aide du cours",
      { ignoreCase: true },
    );
    const locked = await page.request.post("/dashboard/lessons/tutor", {
      headers: {
        "X-Lesson-Owner": reply.request().headers()["x-lesson-owner"],
      },
      data: {
        lesson: level === 2 ? "forloop" : "modules",
        revision: 1,
        action: "hint",
      },
    });
    expect(locked.status()).toBe(403);
    await panel.getByText("Sources du cours (1)").click();
    await expect(panel.locator("details a")).toHaveAttribute(
      "href",
      new RegExp("lesson=" + slug),
    );
    await input.fill("Donne la solution complète");
    await panel.getByRole("button", { name: "Envoyer" }).click();
    await expect(panel).toContainText("Hors du périmètre");
  });
}
