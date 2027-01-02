// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3157,
  physical: 6824,
  overview: 3494,
  unique: 3048,
  sections: 227,
  aliases: 794,
  mechanical: 1534,
});
