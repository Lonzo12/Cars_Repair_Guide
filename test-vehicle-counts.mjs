// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3062,
  physical: 6648,
  overview: 3390,
  unique: 2956,
  sections: 202,
  aliases: 562,
  mechanical: 1534,
});
