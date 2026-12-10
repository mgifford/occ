/** OCC identifier extraction shared by the evaluation shim, the enricher and the grader. */
export const ID_PATTERN = /\b(?:journeys|research|blocks|requirements|gaps|software):[a-z0-9][a-z0-9-]*\b/g;
export const BARE_ID_PATTERN = /\b(?:G\d{2}|OCC-[A-Z]+-R\d{3})\b/g;

/** Every OCC id mentioned anywhere in a payload, not only top-level record ids.
 *  A record field such as related_blocks legitimately exposes ids worth citing. */
export function idsInText(text) {
  return [...new Set([...(text.match(ID_PATTERN) || []), ...(text.match(BARE_ID_PATTERN) || [])])].sort();
}
