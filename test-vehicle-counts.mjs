// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3004,
  physical: 6502,
  overview: 3291,
  unique: 2898,
  sections: 185,
  aliases: 562,
  mechanical: 1534,
});
