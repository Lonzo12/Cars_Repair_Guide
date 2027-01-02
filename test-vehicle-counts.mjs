// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3191,
  physical: 6908,
  overview: 3540,
  unique: 3082,
  sections: 232,
  aliases: 824,
  mechanical: 1534,
});
