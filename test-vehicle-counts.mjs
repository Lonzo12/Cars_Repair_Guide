// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3137,
  physical: 6792,
  overview: 3486,
  unique: 3031,
  sections: 222,
  aliases: 726,
  mechanical: 1534,
});
