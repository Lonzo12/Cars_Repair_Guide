// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2928,
  physical: 6295,
  overview: 3207,
  unique: 2822,
  sections: 175,
  aliases: 539,
  mechanical: 1534,
});
