// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2937,
  physical: 6315,
  overview: 3227,
  unique: 2831,
  sections: 176,
  aliases: 549,
  mechanical: 1534,
});
