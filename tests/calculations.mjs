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
