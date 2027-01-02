// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3122,
  physical: 6770,
  overview: 3469,
  unique: 3016,
  sections: 218,
  aliases: 654,
  mechanical: 1534,
});
