// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2955,
  physical: 6353,
  overview: 3265,
  unique: 2849,
  sections: 178,
  aliases: 553,
  mechanical: 1534,
});
