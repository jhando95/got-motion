// Formatting and sorting helpers for each tool's last commit (`pushedAt`).
const MINUTE = 60_000;
const HOUR = 60 * MINUTE;
const DAY = 24 * HOUR;
const YEAR = 365 * DAY;
const MONTH = YEAR / 12;

const UNITS = [
  ["year", YEAR],
  ["month", MONTH],
  ["day", DAY],
  ["hour", HOUR],
  ["minute", MINUTE],
];

/**
 * Format an ISO `pushedAt` timestamp as a short relative label (for example
 * "updated 3 days ago") with an ISO date tooltip. Returns null if missing or invalid.
 */
export function formatUpdated(pushedAt, now = new Date(), locale = "en") {
  if (!pushedAt) return null;
  const date = new Date(pushedAt);
  if (Number.isNaN(date.getTime())) return null;
  const title = date.toISOString().slice(0, 10);
  const absMs = Math.max(0, now.getTime() - date.getTime());
  if (absMs < MINUTE) return { label: "updated just now", title };
  const relative = new Intl.RelativeTimeFormat(locale, { numeric: "auto" });
  for (const [unit, size] of UNITS) {
    if (absMs >= size) {
      return { label: `updated ${relative.format(-Math.floor(absMs / size), unit)}`, title };
    }
  }
  return { label: "updated just now", title };
}

/**
 * Compare two directory entries by their most recent `pushedAt` timestamp,
 * placing entries without a valid timestamp last.
 */
export function compareByUpdated(a, b, repos) {
  const time = (entry) => {
    const value = repos?.[entry.repo]?.pushedAt;
    const ms = value ? new Date(value).getTime() : NaN;
    return Number.isNaN(ms) ? -Infinity : ms;
  };
  const ta = time(a);
  const tb = time(b);
  if (ta === tb) return 0;
  return tb - ta;
}
