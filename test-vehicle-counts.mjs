// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3011,
  physical: 6534,
  overview: 3307,
  unique: 2905,
  sections: 187,
  aliases: 562,
  mechanical: 1534,
});
