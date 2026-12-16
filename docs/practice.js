"use strict";

// Money and percentages are integer hundredths. Reject grouped or ambiguous numbers.
function hundredths(raw) {
  const match = /^(\d{1,8})(?:[.,](\d{1,2}))?$/.exec(String(raw).trim());
  return match ? Number(match[1]) * 100 + Number((match[2] || "").padEnd(2, "0")) : NaN;
}

function clock(raw) {
  const m = /^([01]\d|2[0-3]):([0-5]\d)$/.exec(raw);
  return m ? Number(m[1]) * 60 + Number(m[2]) : NaN;
}

function appointments(values) {
  const [start, end, pause] = values.slice(0, 3).map(clock);
  const [length, service, cleanup] = values.slice(3).map(s => /^\d{1,4}$/.test(s) ? Number(s) : NaN);
  if (![start, end, length, service, cleanup].every(Number.isFinite) ||
      end <= start || service < 1 || (length && !(pause >= start && pause + length <= end))) return null;
  const slots = [];
  const blocks = length ? [[start, pause], [pause + length, end]] : [[start, end]];
  const step = service + cleanup;
  for (const [a, b] of blocks) {
    for (let t = a; t + step <= b; t += step) slots.push(t);
  }
  return {slots, free: end - start - length - step * slots.length, step};
}

function calculate(key, values) {
  if (key === "aveliva") return appointments(values);
  const n = values.map(hundredths);
  if (!n.every(Number.isSafeInteger)) return null;
  if (key === "duetnest" && n.length === 6) {
    const [a, x, b, y, ab, ba] = n;
    if (x > 10000 || y > 10000) return null;
    const share = Math.floor((a * x + 5000) / 10000) + Math.floor((b * y + 5000) / 10000);
    return {total: a + b, share, balance: share - a - ab + ba};
  }
  if (key === "balnceo" && n.length === 6) {
    const diffs = [1, 3, 5].map(i => n[i] - n[i - 1]);
    return {diffs, changed: diffs.filter(d => d !== 0).length, net: diffs.reduce((a,b) => a+b)};
  }
  if (key === "voltyshare" && n.length === 7) {
    const [c, start, target, point, car, eff, parking] = n;
    const power = Math.min(point, car);
    if (!power || !c || !eff || eff > 10000 || target <= start || target > 10000 ||
        parking % 100 || parking > 144000 || Math.max(point, car, c) > 100000) return null;
    // All factors are bounded integers. Round only the final time up to the next minute.
    const battery = c * (target - start) / 1000000;
    const input = c * (target - start) / (100 * eff);
    const minutes = Math.ceil(c * (target - start) * 60 / (power * eff));
    return {power: power / 100, battery, input, minutes, remaining: parking / 100 - minutes};
  }
  return null;
}

const strings = {
  invalid: ["Enter non-negative amounts with up to two decimals. Percentages cannot exceed 100.", "Вкажіть невід’ємні суми до двох знаків після коми. Відсотки не можуть перевищувати 100.", "Podaj nieujemne kwoty z maksymalnie dwoma miejscami po przecinku. Udział do 100%.", "Nichtnegative Werte mit bis zu zwei Nachkommastellen eingeben. Anteile höchstens 100 %.", "Usa importes no negativos con un máximo de dos decimales y porcentajes de hasta el 100 %."],
  aveliva: ["Check the times within one day and the break within the shift. Use whole minutes and a service of at least one minute.", "Перевірте години в межах дня й перерву в межах зміни. Введіть цілі хвилини, для послуги щонайменше одну.", "Sprawdź godziny w jednym dniu i przerwę w obrębie zmiany. Podaj pełne minuty i co najmniej minutę usługi.", "Zeiten innerhalb eines Tages und Pause innerhalb der Schicht prüfen. Ganze Minuten, Behandlung mindestens eine Minute.", "Comprueba el horario de un solo día y el descanso dentro del turno. Usa minutos enteros y al menos uno para el servicio."],
  voltyshare: ["Target must exceed start (0–100%). Use positive capacity and power up to 1000, efficiency up to 100% and 0–1440 whole parking minutes.", "Ціль має перевищувати початковий заряд (0–100%). Місткість і потужність від 0,01 до 1000, ККД від 0,01 до 100%, стоянка 0–1440 цілих хвилин.", "Cel musi przekraczać stan początkowy (0–100%). Pojemność i moc 0,01–1000, sprawność 0,01–100%, postój 0–1440 pełnych minut.", "Ziel über Start (0–100 %). Kapazität und Leistung 0,01–1000, Wirkungsgrad 0,01–100 %, Parkdauer 0–1440 ganze Minuten.", "El objetivo debe superar el inicio (0–100 %). Capacidad y potencia de 0,01 a 1000, eficiencia de 0,01 a 100 % y de 0 a 1440 minutos enteros."],
  settled: ["Settled", "Усе відшкодовано", "Rozliczone", "Ausgeglichen", "Saldado"],
  total: ["Total", "Усього", "Razem", "Summe", "Total"],
  shares: ["Shares", "Частки", "Udziały", "Anteile", "Partes"],
  changed: ["Mismatched rows", "Рядків із розбіжностями", "Niezgodne wiersze", "Abweichende Zeilen", "Filas con diferencias"],
  net: ["Total difference", "Загальна різниця", "Łączna różnica", "Gesamtdifferenz", "Diferencia total"],
  unit: ["min", "хв", "min", "Min.", "min"],
  spare: ["Time left", "Запас часу", "Pozostały czas", "Restzeit", "Tiempo sobrante"],
  missing: ["Extra time needed", "Бракує часу", "Brakujący czas", "Fehlende Zeit", "Tiempo que falta"],
  input: ["Input", "Від станції", "Ze stacji", "Bezug", "Entrada"],
  battery: ["Battery", "У батарею", "W akumulatorze", "Im Akku", "Batería"],
  energy: ["kWh", "кВт·год", "kWh", "kWh", "kWh"],
  power: ["kW", "кВт", "kW", "kW", "kW"],
  visits: ["Visits", "Візити", "Wizyty", "Termine", "Citas"],
  starts: ["Start times", "Час початку", "Godziny rozpoczęcia", "Startzeiten", "Horas de inicio"],
  checked: ["Items checked", "Перевірено пунктів", "Sprawdzone punkty", "Geprüfte Punkte", "Puntos revisados"],
  wrong: ["Choose one rank higher or lower.", "Виберіть карту на один ранг вище або нижче.", "Wybierz kartę o jeden stopień wyższą lub niższą.", "Eine Stufe höher oder niedriger wählen.", "Elige un valor justo por encima o por debajo."],
  longer: ["End of path. Undo to try a longer chain.", "Кінець шляху. Скасуйте хід і спробуйте довший ланцюжок.", "Koniec ścieżki. Cofnij ruch i spróbuj dłuższego ciągu.", "Ende der Folge. Zurückgehen und längere Folge suchen.", "Fin de la ruta. Deshaz una jugada para buscar una cadena más larga."],
  best: ["Longest chain found.", "Знайдено найдовший ланцюжок.", "To najdłuższy ciąg.", "Längste Folge gefunden.", "Has encontrado la cadena más larga."],
  moves: ["Moves", "Ходи", "Ruchy", "Züge", "Movimientos"]
};

function labels(lang) {
  const i = ["en", "uk", "pl", "de", "es"].indexOf(lang);
  return name => strings[name][i < 0 ? 0 : i];
}

function result(key, values, lang) {
  const t = labels(lang);
  const r = calculate(key, values);
  if (!r) return [t(["aveliva", "voltyshare"].includes(key) ? key : "invalid")];
  function money(n) {
    return (n / 100).toLocaleString(lang, {minimumFractionDigits: 2, maximumFractionDigits: 2});
  }
  if (key === "duetnest") {
    return [r.balance ? (r.balance > 0 ? "A → B   " : "B → A   ") + money(Math.abs(r.balance)) : t("settled"),
      t("total") + "   " + money(r.total),
      t("shares") + "   A · " + money(r.share) + "   /   B · " + money(r.total - r.share)];
  }
  if (key === "balnceo") {
    const diff = n => (n > 0 ? "+" : "") + money(n);
    return [t("changed") + "   " + r.changed, t("net") + "   " + diff(r.net),
      r.diffs.map((d,i) => "ABC"[i] + " " + diff(d)).join("   /   ")];
  }
  const time = n => n + " " + t("unit");
  if (key === "voltyshare") {
    const unit = n => n.toLocaleString(lang, {maximumSignificantDigits: 5}) + " " + t("energy");
    return [time(r.minutes), t(r.remaining < 0 ? "missing" : "spare") + "   " + time(Math.abs(r.remaining)),
      t("battery") + "   " + unit(r.battery) + "   /   " + t("input") + " ≈ " + unit(r.input),
      r.power.toLocaleString(lang) + " " + t("power")];
  }
  const fmt = t => [Math.floor(t / 60), t % 60].map(s => String(s).padStart(2, "0")).join(":");
  return [t("visits") + "   " + r.slots.length, t("spare") + "   " + time(r.free),
    ...(r.slots.length ? [t("starts") + "   " + r.slots.map(fmt).join(" · ")] : [])];
}

// Ranks are unique within each exercise. Recompute the best path from the visible set.
const sets = [[7, 8, 4, 6, 5], [4, 5, 7, 3, 6], [6, 4, 8, 5, 7]];
function longest(top, unused) {
  return Math.max(0, ...unused.filter(n => Math.abs(top - n) === 1)
    .map(n => 1 + longest(n, unused.filter(other => other !== n))));
}

function exercise(box, t, show) {
  const buttons = [...box.querySelectorAll("[data-rank]")];
  const undo = box.querySelector("[data-undo]");
  let index = 0, path = [];
  function paint(mistake = false) {
    const [start, ...options] = sets[index];
    const unused = options.filter(n => !path.includes(n));
    const max = longest(start, options);
    const top = path.at(-1) ?? start;
    buttons.forEach((button, i) => {
      button.textContent = options[i];
      button.disabled = !unused.includes(options[i]);
    });
    box.querySelector("[data-first]").textContent = start;
    undo.disabled = !path.length;
    let hint = mistake ? t("wrong") : "";
    if (!longest(top, unused)) hint = t(path.length === max ? "best" : "longer");
    show([[start, ...path].join(" → "), t("moves") + "   " + path.length + " / " + max, hint]);
  }
  buttons.forEach((button, i) => button.addEventListener("click", () => {
    const value = sets[index][i + 1];
    if (Math.abs((path.at(-1) ?? sets[index][0]) - value) !== 1) return paint(true);
    path.push(value);
    paint();
    (buttons.find(b => !b.disabled && Math.abs(Number(b.textContent) - value) === 1) || undo).focus();
  }));
  undo.addEventListener("click", () => { path.pop(); paint(); });
  box.querySelector("[data-next]").addEventListener("click", () => {
    index = (index + 1) % sets.length;
    path = [];
    paint();
  });
  return () => { index = 0; path = []; paint(); };
}

const patterns = {"7-7":"AAAAAAABBBBBBB", "2-2-3":"AABBAAABBAABBB", "2-2-5-5":"AABBBBBAABBAAA"};
function totals(nights) {
  const a = nights.filter(n => n === "A").length;
  const changes = nights.slice(1).filter((n,i) => n !== nights[i]).length;
  return {a, b:nights.length - a, changes};
}

function calendar(box, show) {
  const controls = [...box.querySelectorAll("[data-pattern]")];
  const nights = [...box.querySelectorAll("[data-night]")];
  const swap = box.querySelector("[data-swap]");
  const opposite = home => home === "A" ? "B" : "A";
  let plan;
  function draw() {
    controls.forEach(button => {
      button.setAttribute("aria-pressed", String(patterns[button.dataset.pattern] === plan.join("")));
    });
    nights.forEach((button,i) => {
      button.querySelector("b").textContent = plan[i];
      button.dataset.home = plan[i];
      button.setAttribute("aria-label", button.dataset.day + " · " + plan[i]);
    });
    const {a,b,changes} = totals(plan);
    show([swap.dataset.nights + "   A " + a + " / B " + b, swap.dataset.changes + "   " + changes]);
  }
  function preset(key) { plan = [...patterns[key]]; draw(); }
  nights.forEach((button,i) => button.addEventListener("click", () => {
    plan[i] = opposite(plan[i]);
    draw();
  }));
  controls.forEach(button => button.addEventListener("click", () => preset(button.dataset.pattern)));
  swap.addEventListener("click", () => { plan = plan.map(opposite); draw(); });
  return () => preset("7-7");
}

function setup(box, lang) {
  const key = box.dataset.practice;
  const t = labels(lang);
  const output = box.querySelector("output");
  const fields = [...box.querySelectorAll("input")];
  function show(lines) {
    output.replaceChildren(...lines.filter(Boolean).map((line, i) => {
      const part = document.createElement(i || line.length > 54 ? "span" : "strong");
      part.textContent = line;
      return part;
    }));
  }
  function update() {
    if (key === "mydoktor") {
      show([t("checked") + "   " + fields.filter(i => i.checked).length + " / " + fields.length]);
    } else {
      if (key === "aveliva") fields[2].disabled = fields[3].value !== "" && Number(fields[3].value) === 0;
      show(result(key, fields.map(i => i.value), lang));
    }
  }
  const reset = key === "postcard-bay" ? exercise(box, t, show) : key === "calendar" ? calendar(box, show) : () => {
    fields.forEach(field => {
      if (field.type === "checkbox") field.checked = false;
      else field.value = field.defaultValue;
    });
    update();
  };
  if (fields.length) box.addEventListener("input", update);
  box.querySelector("[data-reset]").addEventListener("click", reset);
  box.querySelector("[data-print]").addEventListener("click", () => window.print());
  reset();
  box.hidden = false;
}

function setupSharing(block) {
  const button = block.querySelector("[data-copy]");
  const status = block.querySelector("[role=status]");
  const link = block.querySelector("a");
  button.addEventListener("click", async () => {
    // Only the generated permalink is eligible, regardless of input state or incoming query.
    try {
      await navigator.clipboard.writeText(link.href);
      status.textContent = button.dataset.success;
      link.hidden = true;
    } catch {
      status.textContent = button.dataset.manual;
      link.hidden = false;
      link.focus();
    }
  });
  button.hidden = false;
  block.querySelector("small").hidden = false;
}

if (typeof document !== "undefined") {
  for (const box of document.querySelectorAll("[data-practice]")) setup(box, document.documentElement.lang);
  for (const block of document.querySelectorAll(".share-example")) setupSharing(block);
}
if (typeof module !== "undefined") module.exports = {calculate, result, sets, longest, patterns, totals};
