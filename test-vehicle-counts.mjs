// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2923,
  physical: 6286,
  overview: 3198,
  unique: 2817,
  sections: 173,
  aliases: 521,
  mechanical: 1534,
});
