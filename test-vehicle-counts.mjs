// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3143,
  physical: 6795,
  overview: 3486,
  unique: 3034,
  sections: 224,
  aliases: 776,
  mechanical: 1534,
});
