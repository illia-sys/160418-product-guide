"use strict";
// Standalone illustrations. No external libraries, account access or persistence.
function calculate(key, values) {
  const numeric = /^(0|[1-9][0-9]{0,6})([.,][0-9]{1,2})?$/;
  const size = {split: 2, shares: 3, ledger: 3, energy: 2, gap: 3}[key];
  const fields = values.map(v => v.trim());
  if (size !== fields.length || !fields.every(v => numeric.test(v))) {
    return "Enter a non-negative number in each field, with up to 7 digits and 2 decimal places.";
  }
  const [a,b,c] = fields.map(v => Math.round(Number(v.replace(",", ".")) * 100));
  const money = n => "$" + (n / 100).toFixed(2);
  if (key === "split") {
    const delta = Math.abs(a-b);
    if (!delta) return "Both adults paid the same amount. Nothing is outstanding.";
    if (delta % 2) return "The total includes an odd cent. Agree who covers it. The transfer is " +
      money(Math.floor(delta / 2)) + " or " + money(Math.ceil(delta / 2)) +
      (a < b ? " from the first adult to the second." : " from the second adult to the first.");
    return "Equal share " + money((a+b)/2) + ". " +
      (a < b ? "First adult owes the second " : "Second adult owes the first ") + money(delta/2) + ".";
  }
  if (key === "shares") {
    if (c > 10000) return "Choose a percentage between 0 and 100.";
    // Integer cents and hundredths of a percent. Round the first share only.
    const first = Math.floor(((a+b)*c + 5000) / 10000);
    const message = "First share " + money(first) + ". Second share " + money(a+b-first) + ". ";
    if (first === a) return message + "Nothing is outstanding.";
    return message + (first > a ? "First adult owes the second " : "Second adult owes the first ") +
      money(Math.abs(first-a)) + ".";
  }
  if (key === "ledger") {
    const net = b+c-a;
    if (!net) return "The totals balance. Check the entries separately.";
    return (Math.abs(net)/100).toFixed(2) +
      (net < 0 ? " units unaccounted for. Check missing exits." : " excess units. Check for duplicate exits.");
  }
  if (key === "energy") {
    if (!a || !b || b % 100) return "Enter positive power and a positive whole number of minutes.";
    return "Ideal input at constant power is " + ((a/100) * (b/100) / 60).toFixed(2) + " kWh.";
  }
  if ([a,b,c].some(n => n % 100) || !b) return "Use whole minutes and a positive service duration.";
  const left = (a-b-c)/100;
  return left === 0 ? "Exact fit with no time left." :
    left > 0 ? left + " min left in this gap." : "Short by " + Math.abs(left) + " min.";
}

if (typeof document !== "undefined") {
  for (const box of document.querySelectorAll("[data-example]")) {
    const inputs = [...box.querySelectorAll("input")];
    const update = () => {
      box.querySelector("output").textContent = calculate(box.dataset.example, inputs.map(i => i.value));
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
