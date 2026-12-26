// The draft simulator: the same prediction as Python, made in the browser.
// Called by docs/index.html; tests/test_page.py calls predict() through node and compares it with Python.
//   two teams + weights of one moment -> predict() -> chance, interval, work of each pick -> page
"use strict";

// Half width of a 95% interval in standard deviations, as in ratings.py.
const Z95 = 1.96;
// The logistic curve turns a sum of strengths into a chance.
const sigmoid = (logit) => 1 / (1 + Math.exp(-logit));

// The whole model: one sum for the chance and one double sum for the doubt.
function predict(moment, blue, red) {
  // Which effects act: the side, blue champions for blue, red champions against it.
  const signs = [[0, 1], ...blue.map((pick) => [1 + pick, 1]), ...red.map((pick) => [1 + pick, -1])];
  // The best guess is the signed sum of the means.
  const logit = signs.reduce((sum, [effect, sign]) => sum + sign * moment.mean[effect], 0);
  // The variance needs every pair, because the errors of two champions are linked.
  let variance = 0;
  // Rows of the covariance.
  for (const [one, first] of signs) {
    // Columns of the covariance.
    for (const [two, second] of signs) variance += first * second * moment.covariance[one][two];
  }
  // Half of the interval on the logit scale.
  const margin = Z95 * Math.sqrt(variance);
  // The curve is applied last, so the interval stays between 0 and 1.
  return { chance: sigmoid(logit), low: sigmoid(logit - margin), high: sigmoid(logit + margin) };
}

// The hidden rules of the simulated game, with pair effects that the model does not know.
function truth(world, strength, blue, red) {
  // The side advantage and the ten strengths.
  let logit = world.side;
  // Champions add to their own side.
  for (let seat = 0; seat < 5; seat += 1) logit += strength[blue[seat]] - strength[red[seat]];
  // Every position meets every other one.
  for (let one = 0; one < 5; one += 1) {
    // Each pair of team mates is counted once.
    for (let two = one + 1; two < 5; two += 1) logit += world.synergy[blue[one]][blue[two]] - world.synergy[red[one]][red[two]];
    // Each pair of rivals is counted once.
    for (let two = 0; two < 5; two += 1) logit += world.counter[blue[one]][red[two]];
  }
  // From the logit scale to a chance.
  return sigmoid(logit);
}

// The five best champions under one of the three rules.
function bestFive(moment, rule) {
  // The value that the rule sorts by.
  const value = (pick) => {
    // The naive table.
    if (rule === "win_rate") return moment.win_rate[pick];
    // The estimate, minus the doubt when the rule is careful.
    return moment.mean[1 + pick] - (rule === "low" ? Z95 * Math.sqrt(moment.covariance[1 + pick][1 + pick]) : 0);
  };
  // Champions that nobody has played yet cannot be in a table.
  const known = moment.games.flatMap((games, pick) => (games > 0 ? [pick] : []));
  // Highest first, and only five.
  return known.sort((one, two) => value(two) - value(one)).slice(0, 5);
}

// Everything that touches the page is inside this function, so node can load the file too.
function startSimulator() {
  // The numbers travel inside the page, so nothing is downloaded.
  const data = JSON.parse(document.getElementById("weights").textContent);
  // A short way to find an element.
  const find = (id) => document.getElementById(id);
  // The first draft: an ordinary one, with five popular champions on each side.
  const teams = { blue: [14, 2, 5, 24, 0], red: [11, 20, 27, 4, 7] };
  // The page exists in two languages, and this script serves both.
  const language = document.documentElement.lang;
  // Both sentences stand side by side, so a change in one is hard to forget in the other.
  const say = (english, portuguese) => (language === "pt-BR" ? portuguese : english);
  // One decimal with the separator of the language: 58.3 or 58,3.
  const tenth = (value) => value.toLocaleString(language, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  // Style sheets need a point in every language, so places on the scale use this form.
  const place = (value) => `${(100 * value).toFixed(1)}%`;
  // One decimal is enough for a chance.
  const percent = (value) => `${tenth(100 * value)}%`;
  // Points of chance with a sign, for the work of a pick.
  const points = (logit) => `${logit < 0 ? "−" : "+"}${tenth(Math.abs(100 * (sigmoid(logit) - 0.5)))}`;
  // The names of the two sides, for labels and for the table.
  const team = { blue: say("blue", "azul"), red: say("red", "vermelho") };
  // The moment chosen by the reader.
  const now = () => data.moments[Number(find("moment").value)];

  // One option for each moment of the season.
  data.moments.forEach((moment, index) => {
    // The words say how much history is behind the forecast.
    const matches = moment.matches.toLocaleString(language);
    // One patch needs the singular in English; both languages use the same word.
    const patches = `${moment.patches} ${moment.patches === 1 ? "patch" : "patches"}`;
    // The full text of the option.
    const words = `${patches}, ${matches} ${say("matches", "partidas")}`;
    // Option builds an element from plain text.
    find("moment").add(new Option(words, String(index)));
  });

  // Ten selects, one for each seat.
  for (const side of ["blue", "red"]) {
    // Five seats on each side.
    for (let seat = 0; seat < 5; seat += 1) {
      // A native select works with the keyboard and on a phone.
      const select = document.createElement("select");
      // Screen readers need a name for each field.
      select.setAttribute("aria-label", `${team[side]}, ${say("pick", "escolha")} ${seat + 1}`);
      // All champions are offered.
      data.names.forEach((name, pick) => select.add(new Option(name, String(pick))));
      // A new pick changes the draft.
      select.addEventListener("change", () => {
        // The number of the chosen champion.
        const pick = Number(select.value);
        // A champion can be picked once in a match, so the old owner takes ours.
        for (const picks of [teams.blue, teams.red]) {
          // Where the champion is now, if it is in the draft.
          const old = picks.indexOf(pick);
          // Exchange the two picks, so the draft is always legal.
          if (old >= 0) picks[old] = teams[side][seat];
        }
        // The new pick takes its seat.
        teams[side][seat] = pick;
        // Show the new answer.
        show();
      });
      // The field goes into the box of its team.
      find(side).append(select);
    }
  }

  // Draws everything from the state, so the page cannot disagree with the draft.
  function show() {
    // The weights of the chosen moment.
    const moment = now();
    // The forecast of the model.
    const { chance, low, high } = predict(moment, teams.blue, teams.red);
    // The hidden truth.
    const real = truth(data.truth, moment.truth, teams.blue, teams.red);
    // Is the promise compatible with the truth?
    const held = real >= low && real <= high;
    // The verdict in words, because colour alone is not enough.
    const verdict = held ? say("The interval holds the truth.", "O intervalo contém a verdade.") : say("The interval misses the truth.", "O intervalo não contém a verdade.");
    // The forecast with its interval.
    const promise = say(`Blue wins with ${percent(chance)} (95% interval ${percent(low)} to ${percent(high)}).`, `O time azul vence com ${percent(chance)} (intervalo de 95%: ${percent(low)} a ${percent(high)}).`);
    // What only a simulated game can tell.
    const fact = say(`True chance: ${percent(real)}.`, `Chance verdadeira: ${percent(real)}.`);
    // One sentence with the whole answer.
    find("answer").textContent = `${promise} ${fact} ${verdict}`;
    // The band starts at the lower end.
    find("range").style.left = place(low);
    // And is as wide as the interval.
    find("range").style.width = place(high - low);
    // The line of the estimate.
    find("guess").style.left = place(chance);
    // The line of the truth.
    find("real").style.left = place(real);
    // The table is written again from the start.
    find("work").replaceChildren();
    // Blue first, then red.
    for (const side of ["blue", "red"]) {
      // Each seat has a select and a row.
      teams[side].forEach((pick, seat) => {
        // The select follows the state after a fill or a swap.
        find(side).children[seat].value = String(pick);
        // The strength of this champion.
        const centre = moment.mean[1 + pick];
        // Half of its interval.
        const margin = Z95 * Math.sqrt(moment.covariance[1 + pick][1 + pick]);
        // A champion without games has no win rate.
        const rate = moment.games[pick] ? percent(moment.win_rate[pick]) : say("none", "nenhuma");
        // The four cells of the row.
        const cells = [`${data.names[pick]} (${team[side]})`, `${points(centre)} (${points(centre - margin)} ${say("to", "a")} ${points(centre + margin)})`, moment.games[pick].toLocaleString(language), rate];
        // A new row at the end of the table.
        const row = find("work").insertRow();
        // textContent keeps names as text.
        for (const cell of cells) row.insertCell().textContent = cell;
      });
    }
  }

  // Another moment changes the weights, not the draft.
  find("moment").addEventListener("change", show);
  // The trap and its two cures.
  find("fill").addEventListener("click", () => {
    // The five champions of the rule.
    const best = bestFive(now(), find("rule").value);
    // Red picks that blue has taken must be replaced.
    const free = teams.blue.filter((pick) => !best.includes(pick) && !teams.red.includes(pick));
    // Red keeps its other picks and gets old blue ones in place of the lost ones.
    teams.red = teams.red.map((pick) => (best.includes(pick) ? free.pop() : pick));
    // Blue is now the team of the rule.
    teams.blue = best;
    // Show the new answer.
    show();
  });
  // The two chances of a draft and its mirror do not add up to 100%, because blue has an advantage.
  find("swap").addEventListener("click", () => {
    // Exchange the two teams.
    [teams.blue, teams.red] = [teams.red, teams.blue];
    // Show the new answer.
    show();
  });
  // The first answer, before any click.
  show();
}

// In a browser the simulator starts; in node only the functions are used.
if (typeof document !== "undefined") startSimulator();
// CommonJS export for the test, ignored by browsers.
if (typeof module !== "undefined") module.exports = { predict, truth, bestFive };
