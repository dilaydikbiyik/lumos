/**
 * Every area for the listing check and the property-vs-portfolio picker,
 * sorted by name in the reader's locale (ui-audit 5.1).
 *
 * The pickers used to get the table's visible rows: the top five by real
 * change. A reader whose city was not a "winner" could not check their own
 * listing, and the list nudged toward the leaderboard.
 */
export function areaOptions(provinces, locale) {
  return provinces
    .map(p => ({ code: p.code, name: p.province }))
    .sort((a, b) => a.name.localeCompare(b.name, locale))
}
