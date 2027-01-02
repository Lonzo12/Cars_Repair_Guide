// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3116,
  physical: 6756,
  overview: 3455,
  unique: 3010,
  sections: 216,
  aliases: 646,
  mechanical: 1534,
});
