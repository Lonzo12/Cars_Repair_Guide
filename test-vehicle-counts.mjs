// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3189,
  physical: 6906,
  overview: 3538,
  unique: 3080,
  sections: 231,
  aliases: 816,
  mechanical: 1534,
});
