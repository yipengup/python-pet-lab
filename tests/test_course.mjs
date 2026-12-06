import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {CHAPTERS,chapterProgress,readAnswers} from "../web/course.mjs";
const lessons = JSON.parse(readFileSync(new URL("../web/lessons.json", import.meta.url), "utf8"));
test("old five-lesson progress stays in chapter one and chapter two starts empty", () => {
  const completed = ["hello","name","food","mood","graduate"];
  assert.deepEqual(chapterProgress(lessons,completed,1),{done:5,total:5});
  assert.deepEqual(chapterProgress(lessons,completed,2),{done:0,total:5});
  assert.equal(CHAPTERS.length,10);
  assert.equal(lessons.length,50);
  for(const chapter of CHAPTERS) assert.equal(lessons.filter(item => item.chapter === chapter.id).length,5);
  assert.equal(lessons[4].id,"graduate");
});
test("answer storage accepts old saves and rejects malformed data", () => {
  assert.deepEqual(readAnswers(undefined,lessons),{});
  assert.deepEqual(readAnswers({owner:["阿明"]},lessons),{owner:["阿明"]});
  for(const value of [null,[],{owner:[]},{owner:["a\nb"]},{count:["3"]},{unknown:["x"]},{owner:[1]}]) {
    assert.throws(() => readAnswers(value,lessons));
  }
});
