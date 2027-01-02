// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3089,
  physical: 6712,
  overview: 3425,
  unique: 2983,
  sections: 210,
  aliases: 612,
  mechanical: 1534,
});
