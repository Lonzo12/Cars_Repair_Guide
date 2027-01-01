// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3017,
  physical: 6546,
  overview: 3317,
  unique: 2911,
  sections: 189,
  aliases: 562,
  mechanical: 1534,
});
