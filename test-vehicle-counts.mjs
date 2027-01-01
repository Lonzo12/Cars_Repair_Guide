// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2983,
  physical: 6387,
  overview: 3266,
  unique: 2877,
  sections: 181,
  aliases: 562,
  mechanical: 1534,
});
