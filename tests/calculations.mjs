import test from "node:test";
import {strict as assert} from "node:assert";
import calc from "../docs/examples.js";

test("equal split, reversed payer, exact amounts and odd cents", () => {
  assert.match(calc("split", ["240","270"]), /255\.00\. First adult owes the second \$15\.00/);
  assert.match(calc("split", ["270","240"]), /Second adult owes the first \$15\.00/);
  assert.match(calc("split", ["1.20","1,20"]), /Nothing is outstanding/);
  assert.match(calc("split", ["0","0.03"]), /\$0\.01 or \$0\.02 from the first/);
  assert.match(calc("split", ["0.01","0"]), /\$0\.00 or \$0\.01 from the second/);
});
test("custom shares conserve cents, handle either payer and reject over 100 percent", () => {
  assert.equal(calc("shares", ["90","160","60"]), "First share $150.00. Second share $100.00. First adult owes the second $60.00.");
  assert.equal(calc("shares", ["160","90","40"]), "First share $100.00. Second share $150.00. Second adult owes the first $60.00.");
  assert.equal(calc("shares", ["0.01","0","50"]), "First share $0.01. Second share $0.00. Nothing is outstanding.");
  assert.match(calc("shares", ["1","0","33,33"]), /First share \$0.33. Second share \$0.67/);
  assert.match(calc("shares", ["1","0","0"]), /Second adult owes the first \$1.00/);
  assert.match(calc("shares", ["1","0","100"]), /Nothing is outstanding/);
  assert.match(calc("shares", ["0","1","100.01"]), /between 0 and 100/);
});
test("missing and duplicate exits are distinguishable", () => {
  assert.match(calc("ledger", ["300","75","225"]), /totals balance/);
  assert.match(calc("ledger", ["300","75","220"]), /5\.00 units unaccounted/);
  assert.match(calc("ledger", ["300","75","300"]), /75\.00 excess/);
});
test("minutes and kW", () => {
  assert.match(calc("energy", ["7","120"]), /14\.00 kWh/);
  assert.match(calc("energy", ["3,5","30"]), /1\.75 kWh/);
  for (const value of ["0","0.5"]) assert.match(calc("energy", ["7",value]), /positive/);
});
test("appointment buffers, exact fit and invalid fractions", () => {
  assert.match(calc("gap", ["50","45","10"]), /Short by 5 min/);
  assert.match(calc("gap", ["50","45","5"]), /Exact fit/);
  assert.match(calc("gap", ["50","45","0"]), /5 min left/);
  assert.match(calc("gap", ["50","45.5","0"]), /whole minutes/);
});
test("bad values and incomplete input never yield calculated balances", () => {
  for (const value of ["", " ", "a", "-1", "1e3", ".001", "200.001","Infinity","12345678"]) {
    assert.match(calc("split", [value,"90"]), /Enter a non-negative/);
  }
  assert.match(calc("ledger", ["1","5"]), /Enter a non-negative/);
});

test("four translated calculator sets use local decimals and preserve direction", () => {
  const phrases = {
    uk: ["Перша особа","Друга особа","Бракує","кВт·год"],
    pl: ["Pierwsza osoba","Druga osoba","Brakuje","kWh"],
    de: ["Die erste Person","Die zweite Person","Es fehlen","kWh"],
    es: ["La primera persona","La segunda persona","Faltan","kWh"]
  };
  for (const [lang,[a,b,missing,unit]] of Object.entries(phrases)) {
    const cases = [["split",["240","270"],[a,"15,00 USD"]],["shares",["160","90","40"],[b,"60,00 USD"]],
      ["ledger",["300","75","220"],[missing,"5,00"]],["energy",["3,5","30"],["1,75",unit]],
      ["gap",["50","45","10"],[missing,"5"]],["split",["0","0.03"],["0,01","0,02"]],
      ["shares",["20","30","101"],["100"]],["energy",["1","1.2"],[]],["gap",["50","0","1"],[]]];
    for (const [key,args,values] of cases) {
      const out=calc(key,args,lang);
      for (const part of values) assert.ok(out.includes(part),out);
      assert.notEqual(out,calc(key,args));
      assert.doesNotMatch(out,/undefined|NaN|\{\d\}/);
    }
  }
});
