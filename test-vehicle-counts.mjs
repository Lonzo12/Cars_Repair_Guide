// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3031,
  physical: 6578,
  overview: 3336,
  unique: 2925,
  sections: 192,
  aliases: 562,
  mechanical: 1534,
});
