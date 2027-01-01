// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3040,
  physical: 6594,
  overview: 3338,
  unique: 2934,
  sections: 194,
  aliases: 562,
  mechanical: 1534,
});
