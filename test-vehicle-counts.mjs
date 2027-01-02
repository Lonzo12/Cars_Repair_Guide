// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3171,
  physical: 6843,
  overview: 3505,
  unique: 3062,
  sections: 229,
  aliases: 807,
  mechanical: 1534,
});
