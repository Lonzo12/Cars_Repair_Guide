// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2829,
  physical: 6135,
  overview: 3137,
  unique: 2723,
  sections: 167,
  aliases: 462,
  mechanical: 1534,
});
