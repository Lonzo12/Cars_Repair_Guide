// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3139,
  physical: 6794,
  overview: 3486,
  unique: 3033,
  sections: 223,
  aliases: 771,
  mechanical: 1534,
});
