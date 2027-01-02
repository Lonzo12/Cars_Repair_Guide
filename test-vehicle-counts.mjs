// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3162,
  physical: 6831,
  overview: 3498,
  unique: 3053,
  sections: 228,
  aliases: 802,
  mechanical: 1534,
});
