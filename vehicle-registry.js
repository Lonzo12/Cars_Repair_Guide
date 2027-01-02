// Each future vehicle supplies its own reviewed parts manifest and asset root.
// The original Toyota Raum EXZ10 is intentionally the only available vehicle.
import raumManifest from "./model/parts/parts.json" with { type: "json" };
import raumAssemblies from "./model/parts/assemblies.json" with { type: "json" };
import transmissionLayouts from "./model/parts/transmission_layouts.json" with { type: "json" };
import vehicleLayouts from "./model/parts/vehicle_layouts.json" with { type: "json" };

export const DEFAULT_VEHICLE_ID = "toyota-raum-exz10-2000-5efe";
export const vehicleRegistry = Object.freeze({
  [DEFAULT_VEHICLE_ID]: Object.freeze({
    id: DEFAULT_VEHICLE_ID,
    title: "Toyota Raum",
    shortSpec: "2000 · EXZ10 · 5E-FE",
    image: "raum.webp",
    assetRoot: "parts/raum-5efe/",
    manifest: raumManifest,
    parts: Object.freeze(raumManifest.parts),
    assemblies: Object.freeze([...vehicleLayouts.assemblies, ...raumAssemblies.assemblies, ...transmissionLayouts.assemblies]),
  }),
});

const indexes = new Map();
for (const v of Object.values(vehicleRegistry)) {
  const index = new Map();
  for (const part of v.parts) {
    if (index.has(part.id)) throw new Error("Duplicate part ID: " + part.id);
    index.set(part.id, part);
  }
  indexes.set(v.id, index);
}
export const getVehicle = (id = DEFAULT_VEHICLE_ID) =>
  Object.hasOwn(vehicleRegistry, id) ? vehicleRegistry[id] : null;
export const getPart = (vehicleId, partId) =>
  indexes.get(vehicleId)?.get(partId) || null;

// The manifest owns the file path, not a viewer's model-specific literal.
export function partAssetPath(vehicleId, partId) {
  const vehicle = getVehicle(vehicleId),
    part = getPart(vehicleId, partId);
  if (!vehicle || !part) return null;
  const path = part.asset.replace(/^public\//, "");
  if (
    !path.startsWith(vehicle.assetRoot) ||
    !/^[a-zA-Z0-9_/-]+\.glb$/.test(path) ||
    path.includes("..")
  ) {
    throw new Error("Invalid part asset: " + part.id);
  }
  return path;
}
export const isContext = (part) => part.id.startsWith("context.");

const groupDefinitions = [
  ["oil", "Система смазки", "oil"],
  ["air", "Воздушный впуск", "air"],
  ["battery", "Аккумулятор", "battery"],
  ["wiper", "Стеклоочиститель", "wiper"],
  ["headlamp", "Фары", "headlamp"],
  ["washer", "Омыватель", "washer"],
  ["ignition", "Зажигание", "other"],
  ["starter", "Стартер", "other"],
  ["charging", "Генератор", "other"],
  ["shortblock", "Блок цилиндров и КШМ", "other"],
  ["cylinderhead", "Головка блока цилиндров", "other"],
  ["cooling", "Охлаждение", "other"],
  ["timing", "ГРМ", "other"],
  ["oilpump", "Масляный насос", "other"],
  ["drive", "Привод агрегатов", "other"],
  ["mounting", "Опоры двигателя и коробки", "other"],
  ["aircon", "Кондиционер", "other"],
  ["pspump", "Насос ГУР", "other"],
  ["fuel", "Топливная система", "other"],
  ["exhaust", "Выпуск", "other"],
  ["brakes", "Тормоза", "other"],
  ["controls", "Органы управления", "other"],
  ["suspension", "Подвеска", "other"],
  ["steering", "Рулевое управление", "other"],
  ["transmission", "Трансмиссия", "other"],
  ["structure", "Несущий кузов", "other"],
  ["interior", "Салон", "other"],
  ["electrical", "Электроника и датчики", "other"],
];
export const partGroups = Object.freeze(
  groupDefinitions
    .map(([id, title, icon]) => ({ id, title, icon }))
    .concat([{ id: "other", title: "Другие узлы", icon: "other" }]),
);
export function partGroup(part) {
  const section = part.category || part.id.split(".")[1];
  return partGroups.find((g) => g.id === section) || partGroups.at(-1);
}
export function normalizeSearch(value) {
  return String(value ?? "")
    .toLowerCase()
    .replaceAll("ё", "е")
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
}
export function compactSearch(value) {
  return normalizeSearch(value).replaceAll(" ", "");
}
export function filterParts(
  vehicle,
  { query = "", group = "all", showContexts = false } = {},
) {
  const words = normalizeSearch(query).split(" ").filter(Boolean);
  const compact = compactSearch(query);
  return vehicle.parts.filter((part) => {
    if (!showContexts && isContext(part)) return false;
    if (group !== "all" && partGroup(part).id !== group) return false;
    if (!words.length) return true;
    const values = [
      part.nameRu,
      part.nameEn,
      part.id,
      part.oemReference,
      part.variant,
      partGroup(part).title,
    ];
    const hay = normalizeSearch(values.join(" "));
    return (
      words.every((word) => hay.includes(word)) ||
      (compact && values.some((v) => compactSearch(v).includes(compact)))
    );
  });
}
export function assemblyHref(vehicleId, assemblyId) {
  return (
    "#assembly/" +
    encodeURIComponent(vehicleId) +
    "/" +
    encodeURIComponent(assemblyId)
  );
}
export function getAssembly(vehicleId, assemblyId) {
  return (
    getVehicle(vehicleId)?.assemblies?.find((a) => a.id === assemblyId) || null
  );
}
// The modelling datum inherited from the original layout used +X for
// vehicle RH and +Z for the nose. In Three.js Y-up with +Z forward, the
// driver's right is -X. Reflect the whole common-datum scene once at
// the presentation boundary (including exploded positions and handed meshes),
// rather than moving individual pedals away from compatible parts.
const vehicleDatumAssemblies = new Set([
  "vehicle_systems", "engine_bay", "underbody_fuel_exhaust", "front_steering_support",
  "fuel_long_lines", "exhaust_system", "brake_pipe_network", "pedal_controls",
  "parking_brake_cables", "accelerator_cable", "steering_rack", "steering_column", "road_wheels", "body_floor_structure", "body_floor_spare_well", "body_front_structure", "body_front_radiator_frame", "body_windshield_cowl", "body_dash_panel", "body_side_outer", "body_rear_quarter", "body_roof_frame", "body_hood_fenders", "body_hood_hinges_latch", "body_hood_latch_detail", "body_hood_hinge_rh", "body_hood_hinge_lh", "body_hood_control", "body_hood_prop", "body_hood_control_cable", "body_hood_pull_handle", "body_front_headlamps", "body_headlamp_rh", "body_headlamp_lh", "body_front_fascia", "body_front_grille", "body_front_bumper", "body_front_bumper_reinforcement", "body_front_doors", "body_front_door_rh", "body_front_door_lh", "body_front_door_hinges", "body_front_door_hinges_rh", "body_front_door_hinges_lh", "body_front_door_lower_rh", "body_front_door_upper_rh", "body_front_door_check_rh", "body_front_door_lower_lh", "body_front_door_upper_lh", "body_front_door_check_lh", "body_front_door_glazing", "body_slide_latches", "body_slide_latch_rh", "body_slide_latch_lh", "body_slide_latch_front_rh", "body_slide_latch_rear_rh", "body_slide_latch_front_lh", "body_slide_latch_rear_lh", "body_slide_trims", "body_slide_trim_rh", "body_slide_trim_lh", "body_slide_switches", "body_slide_switch_rh", "body_slide_switch_lh", "body_front_belt_buckles", "body_front_belt_buckle_rh", "body_front_belt_buckle_lh", "body_front_belt_buckle_mounted_rh", "body_front_belt_buckle_mounted_lh", "body_front_seat_with_buckle_rh", "body_front_seat_with_buckle_lh", "body_front_belt_complete_rh", "body_front_belt_complete_lh", "body_front_belt_buckles_mounted", "body_front_seats_with_buckles", "body_front_belts_complete", "body_front_belt_webbing", "body_front_belt_webbing_rh", "body_front_belt_webbing_lh", "body_front_belt_outer_rh", "body_front_belt_outer_lh", "body_front_belt_outer_mounted_rh", "body_front_belt_outer_mounted_lh", "body_front_belts_outer", "body_front_belts_outer_mounted", "body_front_floor_carpet", "body_front_floor_carpet_mounted", "body_parking_cable_cover", "body_parking_cable_cover_mounted", "body_rear_floor_carpet", "body_rear_floor_carpet_mounted", "body_rear_floor_box", "body_rear_floor_box_mounted", "body_glove_compartment", "body_glove_compartment_mounted", "body_glove_compartment_detached", "body_instrument_reinforcement", "body_instrument_reinforcement_mounted", "body_lower_instrument_trim", "body_lower_instrument_trim_mounted", "body_lower_instrument_trim_detached", "body_ash_lighter", "body_ash_lighter_mounted", "body_ash_lighter_detached", "body_dash_vents", "body_dash_vents_mounted", "body_dash_vent_center", "body_dash_vent_lh", "body_dash_vent_rh", "body_front_air_ducts", "body_front_air_ducts_mounted", "body_hvac_distributor", "body_hvac_distributor_mounted", "body_instrument_panel", "body_instrument_panel_mounted", "body_standard_spare_deck", "body_standard_spare_deck_reference", "body_front_carpet_clip_mounted", "body_rear_center_lap", "body_rear_center_lap_mounted", "body_rear_seat_with_all_buckles", "body_rear_restraints_complete", "body_rear_belt_buckles", "body_rear_belt_buckle_rh", "body_rear_belt_buckle_lh", "body_rear_belt_buckle_mounted_rh", "body_rear_belt_buckle_mounted_lh", "body_rear_belt_buckles_mounted", "body_rear_seat_with_buckles", "body_rear_outer_with_buckle_rh", "body_rear_outer_with_buckle_lh", "body_rear_outer_with_buckles", "body_rear_belt_webbing", "body_rear_belt_webbing_rh", "body_rear_belt_webbing_lh", "body_rear_belt_outer_rh", "body_rear_belt_outer_lh", "body_rear_belt_outer_mounted_rh", "body_rear_belt_outer_mounted_lh", "body_rear_belts_outer", "body_rear_belts_outer_mounted", "body_rear_belt_retractors", "body_rear_belt_retractor_rh", "body_rear_belt_retractor_lh", "body_rear_belt_retractor_mounted_rh", "body_rear_belt_retractor_mounted_lh", "body_rear_belt_retractors_mounted", "body_front_belt_retractors", "body_front_belt_retractor_rh", "body_front_belt_retractor_lh", "body_front_belt_retractor_mounted_rh", "body_front_belt_retractor_mounted_lh", "body_front_belt_retractors_mounted", "body_front_belt_height", "body_front_belt_height_rh", "body_front_belt_height_lh", "body_front_belt_height_mounted_rh", "body_front_belt_height_mounted_lh", "body_front_belt_height_mounted", "body_rear_seat_retainers", "body_rear_seat_retainers_rh", "body_rear_seat_retainers_lh", "body_rear_seat_finished", "body_rear_seat_finished_mounted", "body_rear_seat_retainer_frames", "body_rear_seat_controls", "body_rear_seat_control_rh_inner", "body_rear_seat_control_rh_outer", "body_rear_seat_control_lh_outer", "body_rear_seat_complete", "body_rear_seat_complete_mounted", "body_rear_seat_controls_frames", "body_rear_seat_adjusters", "body_rear_seat_adjuster_rh_inner", "body_rear_seat_adjuster_rh_outer", "body_rear_seat_adjuster_lh_inner", "body_rear_seat_adjuster_lh_outer", "body_rear_seat_with_adjusters", "body_rear_seat_with_adjusters_mounted", "body_rear_seat_adjusters_frames", "body_rear_headrests", "body_rear_headrest_rh", "body_rear_headrest_lh", "body_rear_headrest_support_rh", "body_rear_headrest_support_lh", "body_rear_seat_with_headrests", "body_rear_seat_with_headrests_mounted", "body_rear_seat_backs", "body_rear_seat_back_rh", "body_rear_seat_back_lh", "body_rear_seat_upholstered", "body_rear_seat_upholstered_mounted", "body_rear_seat_cushion", "body_rear_seat_cushion_frame", "body_rear_seat_cushion_mounted", "body_front_seat_trims", "body_front_seat_trim_rh", "body_front_seat_trim_lh", "body_front_seats_trimmed", "body_front_seat_trimmed_rh", "body_front_seat_trimmed_lh", "body_front_headrests", "body_front_headrest_rh", "body_front_headrest_lh", "body_front_headrest_support_rh", "body_front_headrest_support_lh", "body_front_seats_complete", "body_front_seat_complete_rh", "body_front_seat_complete_lh", "body_front_seat_backs", "body_front_seat_back_rh", "body_front_seat_back_lh", "body_front_seat_back_frame_rh", "body_front_seat_back_frame_lh", "body_front_seats_mounted", "body_front_seat_rh", "body_front_seat_lh", "body_front_seat_cushions", "body_front_seat_cushion_rh", "body_front_seat_cushion_lh", "body_front_seat_cushion_frame_rh", "body_front_seat_cushion_frame_lh", "body_front_seat_cushions_mounted", "body_front_seat_tracks", "body_front_seat_track_mounts", "body_front_seat_tracks_rh", "body_front_seat_tracks_lh", "body_front_seat_track_rh_outer", "body_front_seat_track_rh_inner", "body_front_seat_track_lh_outer", "body_front_seat_track_lh_inner", "body_standard_tools", "body_standard_tool_pouch", "body_standard_chock_open", "body_standard_jack", "body_spare_deck_cover", "body_rear_deck_speakers", "body_rear_deck_speaker_rh", "body_rear_deck_speaker_lh", "body_deck_side", "body_deck_sill", "body_back_seal", "body_back_trim", "body_back_garnish", "body_license_lamps", "body_rear_bumper", "body_rear_reflectors", "body_rear_lamps", "body_rear_lamp_rh", "body_rear_lamp_lh", "body_washer_rear_line", "body_washer_supply", "body_back_washer", "body_back_wiper_arm", "body_back_wiper_motor", "body_back_handle", "body_back_latch", "body_back_hinges", "body_back_glazing", "body_back_door_shell", "body_inner_mirror", "body_sun_visors_and_grips", "body_sun_visors", "body_assist_grips", "body_interior_lamps", "body_map_lamp", "body_room_lamp", "body_headlining", "body_roof_side_trim", "body_roof_side_trim_rh", "body_roof_side_trim_lh", "body_pillar_trim", "body_pillar_trim_rh", "body_pillar_trim_lh", "body_scuff_plates", "body_scuff_plates_rh", "body_scuff_plates_lh", "body_aperture_seals", "body_aperture_seals_rh", "body_aperture_seals_lh", "body_slide_protection", "body_slide_protection_rh", "body_slide_protection_lh", "body_slide_inside_handles", "body_slide_inside_rh", "body_slide_inside_lh", "body_slide_handles", "body_slide_handle_rh", "body_slide_handle_lh", "body_slide_regulator", "body_slide_regulator_rh", "body_slide_regulator_lh", "body_slide_glazing", "body_slide_glazing_rh", "body_slide_glazing_lh", "body_slide_ul", "body_slide_ul_rh", "body_slide_ul_lh", "body_slide_upper_rh", "body_slide_upper_lh", "body_slide_lower_rh", "body_slide_lower_lh", "body_slide_carrier_rh", "body_slide_carrier_lh", "body_slide_rails", "body_slide_rail_rh", "body_slide_rail_lh", "body_rear_slide_doors", "body_rear_slide_door_rh", "body_rear_slide_door_lh", "body_front_door_links", "body_front_door_link_rh", "body_front_door_link_lh", "body_front_mirror_adjusters", "body_front_mirror_adjuster_rh", "body_front_mirror_adjuster_lh", "body_front_door_mirrors", "body_front_door_mirror_rh", "body_front_door_mirror_lh", "body_front_door_switches", "body_front_door_switch_rh", "body_front_door_switch_lh", "body_front_door_armrests", "body_front_door_armrest_rh", "body_front_door_armrest_lh", "body_front_door_speakers", "body_front_door_speaker_rh", "body_front_door_speaker_lh", "body_front_door_trims", "body_front_door_trim_rh", "body_front_door_trim_lh", "body_front_lock_actuators", "body_front_lock_actuator_rh", "body_front_lock_actuator_lh", "body_front_inside_handles", "body_front_inside_handle_rh", "body_front_inside_handle_lh", "body_front_door_latches", "body_front_door_latch_rh", "body_front_door_latch_lh", "body_front_door_handles", "body_front_door_handle_rh", "body_front_door_handle_lh", "body_front_window_regulators", "body_front_regulator_motors", "body_front_regulator_motor_rh", "body_front_regulator_motor_lh", "body_front_window_regulator_rh", "body_front_window_regulator_lh", "body_front_door_glazing_rh", "body_front_door_glazing_lh",
  "rear_axle_beam", "front_stabilizer", "front_engine_undercovers",
]);
export function assemblyPresentation(assembly) {
  if (!vehicleDatumAssemblies.has(assembly?.id))
    return { mirrorX: false, direction: assembly?.direction };
  const views = { rear: [0, 1.0, -1.65], front: [0, .85, 1.65], top: [0, 2, -.12] };
  return {
    mirrorX: true,
    direction: assembly.id === "vehicle_systems" ? [-1.25, .9, 1.65] : (assembly.direction || [1, .72, 1.45]).map((v, i) => i === 0 ? -v : v),
    views,
  };
}
export function assemblyInstances(assembly) {
  return assembly.groups.flatMap((group) =>
    group.instances.map((instance) => ({ ...instance, groupId: group.id })),
  );
}
export function validateAssembly(vehicleId, assembly) {
  const ids = new Set();
  for (const instance of assemblyInstances(assembly)) {
    if (ids.has(instance.id) || !getPart(vehicleId, instance.partId))
      throw new Error("Invalid assembly instance: " + instance.id);
    ids.add(instance.id);
    for (const vector of [
      instance.position,
      instance.rotation,
      instance.explode,
    ])
      if (
        !Array.isArray(vector) ||
        vector.length !== 3 ||
        !vector.every(Number.isFinite)
      )
        throw new Error("Invalid assembly transform: " + instance.id);
  }
  if (
    Array.isArray(assembly.initialVisible) &&
    (!assembly.initialVisible.length ||
      new Set(assembly.initialVisible).size !==
        assembly.initialVisible.length ||
      assembly.initialVisible.some((id) => !ids.has(id)))
  )
    throw new Error("Invalid assembly overview");
  if (assembly.sections) {
    const groups = new Set(assembly.groups.map((g) => g.id));
    const covered = new Set(),
      sectionIds = new Set();
    for (const section of assembly.sections) {
      if (
        sectionIds.has(section.id) ||
        !getAssembly(vehicleId, section.sourceAssembly) ||
        section.sourceAssembly === assembly.id
      )
        throw new Error("Invalid assembly section: " + section.id);
      sectionIds.add(section.id);
      if (section.sharedInstanceIds != null) {
        const shared = section.sharedInstanceIds;
        const own = new Set(section.groupIds.flatMap((g) =>
          assembly.groups.find((x) => x.id === g)?.instances.map((x) => x.id) || []));
        if (!Array.isArray(shared) || new Set(shared).size !== shared.length ||
            shared.some((id) => !ids.has(id) || own.has(id)))
          throw new Error("Invalid shared section instances: " + section.id);
      }
      for (const group of section.groupIds) {
        if (!groups.has(group) || covered.has(group))
          throw new Error("Invalid section group: " + group);
        covered.add(group);
      }
    }
    if (covered.size !== groups.size)
      throw new Error("Incomplete section coverage");
    if (
      !Array.isArray(assembly.initialVisible) ||
      !assembly.initialVisible.length ||
      new Set(assembly.initialVisible).size !==
        assembly.initialVisible.length ||
      assembly.initialVisible.some((id) => !ids.has(id))
    )
      throw new Error("Invalid assembly overview");
    for (const inst of assemblyInstances(assembly)) {
      if (
        !Array.isArray(inst.sectionExplode) ||
        inst.sectionExplode.length !== 3 ||
        !inst.sectionExplode.every(Number.isFinite)
      )
        throw new Error("Invalid assembly section transform: " + inst.id);
    }
    for (const [alias, canonical] of Object.entries(
      assembly.physicalAliases || {},
    )) {
      if (ids.has(alias) || !ids.has(canonical) || alias === canonical)
        throw new Error("Invalid physical alias: " + alias);
    }
  }
  return ids.size;
}
for (const vehicle of Object.values(vehicleRegistry))
  for (const assembly of vehicle.assemblies || [])
    validateAssembly(vehicle.id, assembly);

export function catalogHref(vehicleId = DEFAULT_VEHICLE_ID) {
  return "#parts/" + encodeURIComponent(vehicleId);
}
export function partHref(vehicleId, partId) {
  return (
    "#part/" + encodeURIComponent(vehicleId) + "/" + encodeURIComponent(partId)
  );
}
export function parsePartsRoute(hash) {
  if (hash === "#parts") return { type: "list", vehicleId: DEFAULT_VEHICLE_ID };
  try {
    const segments = hash.slice(1).split("/").map(decodeURIComponent);
    if (segments[0] === "parts" && segments.length === 2)
      return { type: "list", vehicleId: segments[1] };
    if (segments[0] === "assembly" && segments.length === 3)
      return {
        type: "assembly",
        vehicleId: segments[1],
        assemblyId: segments[2],
      };
    if (segments[0] === "part" && segments.length === 3)
      return { type: "detail", vehicleId: segments[1], partId: segments[2] };
    if (["part", "parts", "assembly"].includes(segments[0]))
      return { type: "invalid" };
  } catch {
    if (/^#(?:parts?|assembly)(\/|$)/.test(hash)) return { type: "invalid" };
  }
  return null;
}
