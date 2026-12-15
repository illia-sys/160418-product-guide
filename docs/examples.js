"use strict";
// Standalone illustrations. No external libraries, account access or persistence.
const languages = ["en", "uk", "pl", "de", "es"];
const wording = {
  invalid: ["Enter a non-negative number in each field, with up to 7 digits and 2 decimal places.", "У кожному полі введіть невід’ємне число до 7 цифр перед комою й до 2 після неї.", "W każdym polu wpisz liczbę nieujemną do 7 cyfr przed przecinkiem i 2 po nim.", "In jedes Feld eine nicht negative Zahl mit bis zu 7 Vor- und 2 Nachkommastellen eingeben.", "Introduce un número no negativo en cada campo con hasta 7 cifras enteras y 2 decimales."],
  settled: ["Nothing is outstanding.", "Усе відшкодовано.", "Wszystko rozliczone.", "Kein Betrag offen.", "No queda nada pendiente."],
  odd: ["Agree who covers the odd cent. The transfer is {0} or {1}", "Домовтеся про непарний цент. Переказ становить {0} або {1}", "Ustalcie, kto pokrywa dodatkowy cent. Przelew wynosi {0} lub {1}", "Klären Sie den übrigen Cent. Überweisung von {0} oder {1}", "Acordad quién asume el céntimo sobrante. Transferencia de {0} o {1}"],
  forward: ["from the first adult to the second.", "від першої особи другій.", "od pierwszej osoby do drugiej.", "von der ersten Person an die zweite.", "de la primera persona a la segunda."],
  back: ["from the second adult to the first.", "від другої особи першій.", "od drugiej osoby do pierwszej.", "von der zweiten Person an die erste.", "de la segunda persona a la primera."],
  equal: ["Equal share {0}.", "Кожному по {0}.", "Po {0} na osobę.", "Jeweils {0}.", "Cada persona asume {0}."],
  first: ["First adult owes the second {0}.", "Перша особа має повернути другій {0}.", "Pierwsza osoba oddaje drugiej {0}.", "Die erste Person erstattet der zweiten {0}.", "La primera persona debe devolver {0} a la segunda."],
  second: ["Second adult owes the first {0}.", "Друга особа має повернути першій {0}.", "Druga osoba oddaje pierwszej {0}.", "Die zweite Person erstattet der ersten {0}.", "La segunda persona debe devolver {0} a la primera."],
  percent: ["Choose a percentage between 0 and 100.", "Введіть відсоток від 0 до 100.", "Wpisz procent od 0 do 100.", "Prozentsatz zwischen 0 und 100 eingeben.", "Introduce un porcentaje entre 0 y 100."],
  portions: ["First share {0}. Second share {1}.", "Перша частка {0}. Друга частка {1}.", "Pierwszy udział {0}. Drugi udział {1}.", "Erster Anteil {0}. Zweiter Anteil {1}.", "Primera cuota {0}. Segunda cuota {1}."],
  balanced: ["The totals balance. Check the entries separately.", "Суми збігаються. Перевірте окремі записи.", "Sumy się zgadzają. Sprawdź osobne wpisy.", "Die Summen stimmen. Prüfen Sie einzelne Einträge.", "Los totales cuadran. Comprueba cada apunte."],
  short: ["{0} units unaccounted for. Check missing exits.", "Бракує {0}. Перевірте пропущені виходи.", "Brakuje {0}. Sprawdź pominięte wyjścia.", "Es fehlen {0} Einheiten. Fehlende Abgänge prüfen.", "Faltan {0} unidades. Comprueba las salidas omitidas."],
  excess: ["{0} excess units. Check for duplicate exits.", "Надлишок {0}. Перевірте повторні виходи.", "Nadwyżka {0}. Sprawdź powtórzone wyjścia.", "Überschuss von {0} Einheiten. Doppelte Abgänge prüfen.", "Sobran {0} unidades. Comprueba si hay salidas duplicadas."],
  power: ["Enter positive power and a positive whole number of minutes.", "Введіть додатну потужність і цілу кількість хвилин понад нуль.", "Podaj dodatnią moc i dodatnią liczbę pełnych minut.", "Positive Leistung und positive ganze Minuten eingeben.", "Indica una potencia positiva y minutos enteros mayores que cero."],
  energy: ["Ideal input at constant power is {0} kWh.", "За сталої потужності на вході буде {0} кВт·год.", "Przy stałej mocy energia na wejściu wynosi {0} kWh.", "Bei konstanter Leistung werden rechnerisch {0} kWh zugeführt.", "La energía teórica de entrada a potencia constante es de {0} kWh."],
  minutes: ["Use whole minutes and a positive service duration.", "Введіть цілі хвилини. Тривалість послуги має бути більшою за нуль.", "Wprowadź pełne minuty i dodatni czas usługi.", "Ganze Minuten und positive Dauer der Leistung eingeben.", "Usa minutos enteros y una duración del servicio mayor que cero."],
  exact: ["Exact fit with no time left.", "Часу вистачає рівно.", "Wystarcza dokładnie na czas.", "Passt genau, ohne Zeitreserve.", "Encaja sin margen."],
  left: ["{0} min left in this gap.", "Залишається {0} хв.", "Pozostaje {0} min.", "Noch {0} Min. frei.", "Quedan {0} min."],
  late: ["Short by {0} min.", "Бракує {0} хв.", "Brakuje {0} min.", "Es fehlen {0} Min.", "Faltan {0} min."]
};
function calculate(key, values, lang="en") {
  const language = languages.indexOf(lang);
  const say = (code, ...args) => wording[code][language].replace(/\{(\d)\}/g, (_,i) => args[i]);
  const decimal = n => n.toFixed(2).replace(".", lang === "en" ? "." : ",");
  const money = n => lang === "en" ? "$" + decimal(n/100) : decimal(n/100) + " USD";
  const fields = values.map(v => v.trim());
  const size = {split: 2, shares: 3, ledger: 3, energy: 2, gap: 3}[key];
  if (size !== fields.length || !fields.every(v => /^(0|[1-9][0-9]{0,6})([.,][0-9]{1,2})?$/.test(v))) return say("invalid");
  const [a,b,c] = fields.map(v => Math.round(Number(v.replace(",", "."))*100));
  const transfer = n => !n ? say("settled") : say(n > 0 ? "first" : "second", money(Math.abs(n)));
  if (key === "split") {
    const delta = Math.abs(a-b);
    if (delta % 2) return say("odd",money(Math.floor(delta/2)),money(Math.ceil(delta/2))) + " " + say(a < b ? "forward" : "back");
    return say("equal", money((a+b)/2)) + " " + transfer((b-a)/2);
  }
  if (key === "shares") {
    if (c > 10000) return say("percent");
    const first = Math.floor(((a+b)*c + 5000) / 10000);
    return say("portions",money(first),money(a+b-first)) + " " + transfer(first-a);
  }
  if (key === "ledger") {
    const net = b+c-a;
    return !net ? say("balanced") : say(net < 0 ? "short" : "excess",decimal(Math.abs(net)/100));
  }
  if (key === "energy") {
    if (!a || !b || b % 100) return say("power");
    return say("energy",decimal((a/100) * (b/100) / 60));
  }
  if ([a,b,c].some(n => n % 100) || !b) return say("minutes");
  const left = (a-b-c)/100;
  return left === 0 ? say("exact") : say(left > 0 ? "left" : "late",Math.abs(left));
}

if (typeof document !== "undefined") {
  for (const box of document.querySelectorAll("[data-example]")) {
    const inputs = [...box.querySelectorAll("input")];
    const update = () => {
      box.querySelector("output").textContent = calculate(box.dataset.example, inputs.map(i => i.value), document.documentElement.lang);
    };
    box.addEventListener("input", update);
    box.querySelector("button").addEventListener("click", () => {
      inputs.forEach(i => {i.value = i.defaultValue;});
      update();
    });
    update();
    box.hidden = false;
  }
}
if (typeof module !== "undefined") module.exports = calculate;
