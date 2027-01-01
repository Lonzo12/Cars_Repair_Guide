// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3025,
  physical: 6562,
  overview: 3333,
  unique: 2919,
  sections: 191,
  aliases: 562,
  mechanical: 1534,
});
