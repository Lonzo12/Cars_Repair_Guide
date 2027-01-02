// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3105,
  physical: 6738,
  overview: 3439,
  unique: 2999,
  sections: 214,
  aliases: 626,
  mechanical: 1534,
});
