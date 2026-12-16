"use strict";

(() => {
  const byId = id => document.getElementById(id);
  const day = byId("day"), before = byId("before"), after = byId("after");
  const message = byId("message"), state = byId("state"), copy = byId("copy");
  const reminder = state.textContent;
  const lang = document.documentElement.lang;
  const dates = new Intl.DateTimeFormat(lang === "en" ? "en-US" : lang,
    {day:"numeric", month:"long", year:"numeric", timeZone:"UTC"});
  const times = new Intl.DateTimeFormat("en-US", {hour:"numeric", minute:"2-digit", timeZone:"UTC"});
  const time = input => lang === "en" ? times.format(input.valueAsDate) : input.value;
  const key = d => [d.getFullYear(), d.getMonth()+1, d.getDate()]
    .map(n => String(n).padStart(2,"0")).join("-");
  let me = true;

  function update() {
    day.min = key(new Date());
    byId("me").setAttribute("aria-pressed", String(me));
    byId("them").setAttribute("aria-pressed", String(!me));
    const valid = [day,before,after].every(input => input.validity.valid && input.valueAsDate)
      && before.value !== after.value;
    byId("warn").hidden = valid;
    state.hidden = !valid;
    copy.disabled = !valid;
    state.textContent = reminder;
    const template = me ? message.dataset.first : message.dataset.second;
    message.textContent = valid ? template.replace("{d}",dates.format(day.valueAsDate))
      .replace("{a}",time(before)).replace("{b}",time(after)) + " " + message.dataset.ending : "";
  }

  function reset() {
    const sample = new Date();
    sample.setDate(sample.getDate()+2);
    day.value = key(sample);
    before.value = "17:00";
    after.value = "18:00";
    me = true;
    update();
  }

  for (const input of [day,before,after]) input.addEventListener("input",update);
  byId("me").onclick = () => { me = true; update(); };
  byId("them").onclick = () => { me = false; update(); };
  byId("reset").onclick = reset;
  copy.onclick = async () => {
    update();
    if (copy.disabled) return;
    const text = message.textContent;
    try {
      await navigator.clipboard.writeText(text);
      if (message.textContent === text) state.textContent = state.dataset.copied;
    } catch {
      if (message.textContent !== text) return;
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.selectAllChildren(message);
      state.textContent = state.dataset.select;
    }
  };
  reset();
  byId("composer").hidden = false;
})();
