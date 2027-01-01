// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2912,
  physical: 6260,
  overview: 3193,
  unique: 2806,
  sections: 172,
  aliases: 513,
  mechanical: 1534,
});
