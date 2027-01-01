// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2995,
  physical: 6472,
  overview: 3287,
  unique: 2889,
  sections: 183,
  aliases: 562,
  mechanical: 1534,
});
