// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3043,
  physical: 6606,
  overview: 3348,
  unique: 2937,
  sections: 196,
  aliases: 562,
  mechanical: 1534,
});
