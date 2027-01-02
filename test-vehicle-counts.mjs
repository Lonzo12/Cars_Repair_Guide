// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3073,
  physical: 6682,
  overview: 3411,
  unique: 2967,
  sections: 206,
  aliases: 566,
  mechanical: 1534,
});
