// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3097,
  physical: 6726,
  overview: 3439,
  unique: 2991,
  sections: 212,
  aliases: 620,
  mechanical: 1534,
});
