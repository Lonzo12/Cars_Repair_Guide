// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3134,
  physical: 6789,
  overview: 3485,
  unique: 3028,
  sections: 221,
  aliases: 684,
  mechanical: 1534,
});
