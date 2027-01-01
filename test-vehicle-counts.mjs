// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3054,
  physical: 6634,
  overview: 3376,
  unique: 2948,
  sections: 200,
  aliases: 562,
  mechanical: 1534,
});
