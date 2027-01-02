// Fixed expected totals for the currently verified vehicle catalogue.
// Update these deliberately when a batch changes the canonical assembly.
// This fixture is independent of the registry implementation under test.
export const GLOBAL_COUNTS = Object.freeze({
  catalog: 3081,
  physical: 6698,
  overview: 3411,
  unique: 2975,
  sections: 208,
  aliases: 570,
  mechanical: 1534,
});
