// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2897,
  physical: 6234,
  overview: 3182,
  unique: 2791,
  sections: 171,
  aliases: 508,
  mechanical: 1534,
});
