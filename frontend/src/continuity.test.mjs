import assert from "node:assert/strict";
import { test } from "node:test";
import { transitionCard } from "./continuity.mjs";
const first = {
  meaning: "Original problem",
  unknown: "Not confirmed",
  steps: ["First", "Old option"],
  officer: "Old question",
};
const next = {
  ...first,
  steps: ["First", "New option"],
  officer: "New question",
};
test("first plan starts at stage one", () => {
  const x = transitionCard(null, 2, [], {
    card: first,
    reply: "Original problem",
  });
  assert.equal(x.stage, 0);
  assert.equal(x.spoken, "Original problem Not confirmed");
});
test("revised plan preserves stage and speaks only new advice", () => {
  const x = transitionCard(first, 1, ["First", "Old option"], {
    card: next,
    reply: "New option",
  });
  assert.equal(x.stage, 1);
  assert.equal(x.spoken, "New option");
  assert.deepEqual(x.checked, ["First"]);
  assert.equal(x.card, next);
});
test("clarification keeps card and stage; updated plan resumes there", () => {
  const x = transitionCard(first, 2, ["First"], {
    card: null,
    reply: "Can your owner help?",
  });
  assert.equal(x.card, first);
  assert.equal(x.stage, 2);
  assert.equal(x.clarifying, true);
  assert.equal(x.spoken, "Can your owner help?");
  const y = transitionCard(x.card, x.stage, x.checked, {
    card: next,
    reply: "New option",
  });
  assert.equal(y.stage, 2);
  assert.equal(y.clarifying, false);
  assert.deepEqual(y.checked, ["First"]);
});
