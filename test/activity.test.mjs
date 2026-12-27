import { test } from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { compareByUpdated, formatUpdated } from "../site/activity.js";

const NOW = new Date("2026-12-27T12:00:00.000Z");
const MINUTE = 60_000;
const HOUR = 60 * MINUTE;
const DAY = 24 * HOUR;

test("formatUpdated returns null for missing or invalid timestamps", () => {
  assert.equal(formatUpdated(undefined, NOW), null);
  assert.equal(formatUpdated(null, NOW), null);
  assert.equal(formatUpdated("", NOW), null);
  assert.equal(formatUpdated("not-a-date", NOW), null);
});

test("formatUpdated formats relative commit times and exposes the ISO date as title", () => {
  const ago = (ms) => new Date(NOW.getTime() - ms).toISOString();
  assert.deepEqual(formatUpdated(ago(10_000), NOW), { label: "updated just now", title: "2026-12-27" });
  assert.deepEqual(formatUpdated(ago(-5 * MINUTE), NOW), { label: "updated just now", title: "2026-12-27" });
  assert.deepEqual(formatUpdated(ago(10 * MINUTE), NOW), { label: "updated 10 minutes ago", title: "2026-12-27" });
  assert.deepEqual(formatUpdated(ago(5 * HOUR), NOW), { label: "updated 5 hours ago", title: "2026-12-27" });
  assert.deepEqual(formatUpdated(ago(23.8 * HOUR), NOW), { label: "updated 23 hours ago", title: "2026-12-26" });
  assert.deepEqual(formatUpdated(ago(1 * DAY), NOW), { label: "updated yesterday", title: "2026-12-26" });
  assert.deepEqual(formatUpdated(ago(3 * DAY), NOW), { label: "updated 3 days ago", title: "2026-12-24" });
  assert.deepEqual(formatUpdated(ago(70 * DAY), NOW), { label: "updated 2 months ago", title: "2026-10-18" });
  assert.deepEqual(formatUpdated(ago(364 * DAY), NOW), { label: "updated 11 months ago", title: "2025-12-28" });
  assert.deepEqual(formatUpdated(ago(365 * DAY), NOW), { label: "updated last year", title: "2025-12-27" });
  assert.deepEqual(formatUpdated(ago(800 * DAY), NOW), { label: "updated 2 years ago", title: "2024-10-18" });
});

test("compareByUpdated sorts newest commits first and puts missing or invalid dates last", () => {
  const repos = {
    "a/old": { pushedAt: "2025-01-10T00:00:00Z" },
    "b/newest": { pushedAt: "2026-12-26T00:00:00Z" },
    "c/middle": { pushedAt: "2026-06-15T00:00:00Z" },
    "d/invalid": { pushedAt: "bad-date" },
  };
  const entries = [
    { repo: "e/missing" },
    { repo: "a/old" },
    { repo: "d/invalid" },
    { repo: "c/middle" },
    { repo: "b/newest" },
  ];
  const sorted = [...entries].sort((a, b) => compareByUpdated(a, b, repos));
  assert.deepEqual(
    sorted.map((entry) => entry.repo),
    ["b/newest", "c/middle", "a/old", "e/missing", "d/invalid"],
  );
  // Safe when stats.repos is missing altogether.
  assert.equal(compareByUpdated({ repo: "a/old" }, { repo: "b/newest" }, undefined), 0);
});

test("site/index.html and site/app.js expose the updated meta line and sort option", async () => {
  const [html, app] = await Promise.all([
    readFile(new URL("../site/index.html", import.meta.url), "utf8"),
    readFile(new URL("../site/app.js", import.meta.url), "utf8"),
  ]);
  assert.match(html, /<option value="updated">Recently updated<\/option>/);
  assert.match(app, /import\s*\{[^}]*formatUpdated[^}]*\}\s*from\s*"\.\/activity\.js"/);
  assert.match(app, /formatUpdated\(info\.pushedAt\)/);
  assert.match(app, /state\.sort === "updated"/);
});
