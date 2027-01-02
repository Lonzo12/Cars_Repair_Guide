// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3127,
  physical: 6782,
  overview: 3481,
  unique: 3021,
  sections: 219,
  aliases: 658,
  mechanical: 1534,
});
