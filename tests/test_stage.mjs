import test from "node:test";
import assert from "node:assert/strict";
import {visualState, readCompanion} from "../web/stage.mjs";

test("old version-one progress unlocks the companion and chapter scarf", () => {
  assert.equal(visualState([]).hatched, false);
  assert.equal(visualState(["hello"]).hatched, true);
  assert.equal(visualState(["hello"]).scarf, false);
  assert.equal(visualState(["graduate"]).scarf, true);
});
test("code results preserve actual berry values including zero", () => {
  for(const value of [0,5,12,100]) assert.equal(visualState([], {berries:value}).berries, value);
  for(const value of [-1,1.5,"5",true,Infinity]) assert.equal(visualState([], {berries:value}).berries, null);
  assert.equal(visualState([], {name:"小".repeat(100)}).name.length, 40);
});

test("old saves remain compatible and new companion state is bounded", () => {
  assert.deepEqual(readCompanion(undefined), {});
  assert.deepEqual(readCompanion({name:"小芽",mood:"开心",berries:0}), {name:"小芽",mood:"开心",berries:0});
  for(const value of [null,[],{berries:-1},{berries:Infinity},{berries:1000000},{mood:"好".repeat(61)}]) {
    assert.throws(() => readCompanion(value));
  }
  const payload = '<img src=x onerror=alert(1)>';
  assert.equal(readCompanion({name:payload}).name, payload);
});

test("Unicode character limits match Python string slicing", () => {
  const name = "🐰".repeat(40);
  assert.equal(readCompanion({name}).name, name);
  assert.equal(visualState([], {name:name + "🐰"}).name, name);
});

test("juice quantities persist without allowing invalid numeric values", () => {
  assert.equal(readCompanion({juice:2.5}).juice, 2.5);
  assert.equal(visualState([], {juice:2.5}).juice, 2.5);
  for(const value of [NaN,Infinity,-1,1001,"2.5"]) assert.throws(() => readCompanion({juice:value}));
});
