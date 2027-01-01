// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2838,
  physical: 6158,
  overview: 3150,
  unique: 2732,
  sections: 168,
  aliases: 486,
  mechanical: 1534,
});
