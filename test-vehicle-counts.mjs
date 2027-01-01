// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2957,
  physical: 6358,
  overview: 3266,
  unique: 2851,
  sections: 179,
  aliases: 562,
  mechanical: 1534,
});
