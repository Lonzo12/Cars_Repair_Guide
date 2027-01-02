// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3065,
  physical: 6664,
  overview: 3405,
  unique: 2959,
  sections: 204,
  aliases: 562,
  mechanical: 1534,
});
