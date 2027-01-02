// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3131,
  physical: 6786,
  overview: 3482,
  unique: 3025,
  sections: 220,
  aliases: 677,
  mechanical: 1534,
});
