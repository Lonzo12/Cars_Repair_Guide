// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3183,
  physical: 6894,
  overview: 3534,
  unique: 3074,
  sections: 230,
  aliases: 811,
  mechanical: 1534,
});
