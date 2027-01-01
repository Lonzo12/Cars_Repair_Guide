// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 2926,
  physical: 6289,
  overview: 3201,
  unique: 2820,
  sections: 174,
  aliases: 531,
  mechanical: 1534,
});
