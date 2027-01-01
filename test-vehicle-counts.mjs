// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2984,
  physical: 6388,
  overview: 3267,
  unique: 2878,
  sections: 181,
  aliases: 562,
  mechanical: 1534,
});
