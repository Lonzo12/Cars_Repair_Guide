// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3151,
  physical: 6805,
  overview: 3490,
  unique: 3042,
  sections: 226,
  aliases: 787,
  mechanical: 1534,
});
