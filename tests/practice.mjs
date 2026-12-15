import test from "node:test";
import { strict as assert } from "node:assert";
import api from "../docs/practice.js";
const { calculate, result, sets, longest } = api;

test("count only the thirteen internal boundaries and permit a one-night exception", () => {
  const {patterns, totals} = api;
  for (const [name,changes] of [["7-7",1],["2-2-3",5],["2-2-5-5",4]]) {
    const nights = [...patterns[name]];
    assert.equal(nights.length,14);
    assert.deepEqual(totals(nights),{a:7,b:7,changes});
    assert.deepEqual(totals(nights.map(x=>x === "A" ? "B" : "A")),{a:7,b:7,changes});
  }
  const week = [...patterns["7-7"]];
  week[2] = "B";
  assert.deepEqual(totals(week),{a:6,b:8,changes:3});
  assert.equal(patterns["2-2-5-5"].slice(0,4),"AABB");
  assert.equal(patterns["2-2-5-5"].slice(7,11),"AABB");
});

test("split each bill separately and deduct prior payments once", () => {
  const calc = (...args) => calculate("duetnest", args);
  assert.deepEqual(calc(90,50,160,60,15,0), {total:25000, share:14100, balance:3600});
  assert.equal(calc(90,60,160,60,15,0).balance,4500);
  assert.equal(calc(90,50,160,60,51,0).balance,0);
  assert.equal(calc(90,50,160,60,55,0).balance,-400);
  assert.equal(calc(90,50,160,60,55,4).balance,0);
  assert.equal(calc("0,01",50,"0.01",50,0,0).share,2);
  assert.equal(calc(90,0,160,100,0,0).balance,7000);
  for (const v of ["", "1.234", "5e1", -1, 101, "1 00", "0x1"]) {
    assert.equal(calc(90,v,160,60,0,0), null);
  }
});

test("balanced totals do not hide offsetting ledger differences", () => {
  const ledger = (...args) => calculate("balnceo",args);
  assert.deepEqual(ledger(80,90,120,110,0,0),{diffs:[1000,-1000,0],net:0,changed:2});
  assert.equal(ledger(80,80,120,110,0,0).net,-1000);
  assert.equal(ledger(80,80,120,120,0,0).changed,0);
  assert.equal(ledger(80,80,120,120,0,""),null);
});

test("duration uses the limiting power, losses and conservative rounding", () => {
  const ev = (...args) => calculate("voltyshare",args);
  assert.deepEqual(ev(60,20,80,7,11,90,300),{power:7,battery:36,input:40,minutes:343,remaining:-43});
  assert.equal(ev(60,20,80,7,"3,5",90,300).minutes,686);
  assert.equal(ev(60,20,80,12,12,100,180).remaining,0);
  assert.equal(ev(60,20,80,12,12,100,181).remaining,1);
  assert.equal(ev(60,0,100,0,7,90,50),null);
  assert.equal(ev(60,0,100,7,7,0,50),null);
  assert.equal(ev(60,0,100,7,7,90,"1,5"),null);
  assert.equal(ev(60,85,80,7,7,90,50),null);
  assert.equal(ev(60,20,101,7,7,90,50),null);
});

test("a service and cleanup cannot straddle the break", () => {
  const plan = (...args) => calculate("aveliva",args);
  assert.deepEqual(plan("09:00","13:00","10:30",30,35,10),{slots:[540,585,660,705],free:30,step:45});
  assert.deepEqual(plan("09:00","13:00","10:20",30,35,10).slots,[540,650,695]);
  assert.deepEqual(plan("09:00","09:44","",0,35,10).slots,[]);
  assert.deepEqual(plan("09:00","09:45","",0,35,10).slots,[540]);
  assert.equal(plan("09:00","13:00","12:55",30,35,10),null);
  assert.equal(plan("09:00","08:00","",0,35,10),null);
  assert.equal(plan("09:00","13:00","",0,0,0),null);
});

test("the three distinct puzzles honor adjacency and no reuse", () => {
  assert.equal(sets.length,3);
  assert.deepEqual(sets.map(([start,...others])=>longest(start,others)), [3,3,2]);
  for (const set of sets) assert.equal(new Set(set).size,5);
  assert.equal(longest(8,[4,6,5]),0);
  assert.equal(longest(6,[8,4,5]),2);
});

test("all five locales have distinct, non-empty results and errors", () => {
  const langs = ["en","uk","pl","de","es"];
  for (const [key, values] of Object.entries({
    duetnest:[90,50,160,60,15,0],balnceo:[80,90,120,110,0,0],
    voltyshare:[60,20,80,7,11,90,300],aveliva:["09:00","13:00","10:30",30,35,10]
  })) {
    for (const sample of [values,values.map(()=> "")]) {
      const texts = langs.map(lang=>result(key,sample,lang).join(" "));
      assert.equal(new Set(texts).size,5);
      for (const text of texts) assert.doesNotMatch(text,/undefined|NaN|Infinity|^$/);
    }
  }
});
