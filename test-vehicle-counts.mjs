// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2875,
  physical: 6198,
  overview: 3176,
  unique: 2769,
  sections: 170,
  aliases: 492,
  mechanical: 1534,
});
