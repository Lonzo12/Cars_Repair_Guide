// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3146,
  physical: 6798,
  overview: 3489,
  unique: 3037,
  sections: 225,
  aliases: 784,
  mechanical: 1534,
});
