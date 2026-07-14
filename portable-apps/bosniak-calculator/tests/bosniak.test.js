"use strict";

const assert = require("node:assert/strict");
const { classify } = require("../bosniak.js");

const base = {
  modality: "ct",
  applicability: "yes",
  differentials: "yes",
  contentPattern: "ct_morphology",
  wall: "thin",
  septa: "none",
  nodule: "none",
  calcification: "none"
};

function expectCategory(name, overrides, expected) {
  const result = classify({ ...base, ...overrides });
  assert.equal(result.category, expected, `${name}: ${result.reason}`);
}

expectCategory("simple CT cyst", { contentPattern: "ct_simple_complete" }, "I");
expectCategory("simple content plus calcification", { contentPattern: "ct_simple_complete", calcification: "present" }, "II");
expectCategory("one to three thin enhancing septa", { septa: "fewThin" }, "II");
expectCategory("unenhanced CT at least 70 HU", { contentPattern: "ct_hyper70" }, "II");
expectCategory("portal venous 21 to 30 HU", { contentPattern: "ct_portal21" }, "II");
expectCategory("many thin enhancing septa", { septa: "manyThin" }, "IIF");
expectCategory("3 mm wall", { wall: "minimal" }, "IIF");
expectCategory("3 mm septum", { septa: "minimal" }, "IIF");
expectCategory("MRI heterogeneous T1 FS", { modality: "mri", contentPattern: "mri_t1_heterogeneous" }, "IIF");
expectCategory("4 mm wall", { wall: "thick" }, "III");
expectCategory("irregular septum", { septa: "irregular" }, "III");
expectCategory("obtuse protrusion under 4 mm", { nodule: "obtuseSmall" }, "III");
expectCategory("acute margin nodule", { nodule: "acute" }, "IV");
expectCategory("obtuse nodule at least 4 mm", { nodule: "obtuseLarge" }, "IV");
expectCategory("highest category wins", { wall: "minimal", septa: "manyThin", nodule: "acute" }, "IV");
expectCategory("MRI T2 CSF-like", { modality: "mri", contentPattern: "mri_t2_csf" }, "II");

assert.equal(classify({ ...base, applicability: "no" }).category, null, "solid mass must not be classified");
assert.equal(classify({ ...base, differentials: "no" }).category, null, "unexcluded differential must not be classified");
assert.equal(classify({ ...base, wall: "unassessable" }).category, null, "unassessable feature must not be classified");
assert.equal(classify({ ...base, calcification: "obscuring" }).category, null, "obscuring calcification needs MRI");
assert.equal(classify({ ...base, contentPattern: "ct_heterogeneous" }).category, null, "heterogeneous nonenhancing CT mass needs MRI");
assert.equal(classify({ ...base, applicability: "unclear" }).tone, "pending", "incomplete gate remains pending");

const patterns = {
  ct: ["ct_morphology", "ct_simple_complete", "ct_simple_unenhanced", "ct_hyper70", "ct_nonenhancing20", "ct_portal21", "ct_too_small", "ct_heterogeneous", "ct_incomplete"],
  mri: ["mri_morphology", "mri_simple_complete", "mri_t2_csf", "mri_t1_marked", "mri_t1_heterogeneous", "mri_incomplete"]
};
const walls = ["thin", "minimal", "thick", "irregular", "unassessable"];
const septa = ["none", "fewThin", "manyThin", "minimal", "thick", "irregular", "unassessable"];
const nodules = ["none", "obtuseSmall", "acute", "obtuseLarge", "unassessable"];
const calcifications = ["none", "present", "obscuring"];
const allowedCategories = new Set([null, "I", "II", "IIF", "III", "IV"]);
let combinations = 0;

for (const modality of ["ct", "mri"]) {
  for (const contentPattern of patterns[modality]) {
    for (const wall of walls) {
      for (const septum of septa) {
        for (const nodule of nodules) {
          for (const calcification of calcifications) {
            const result = classify({ ...base, modality, contentPattern, wall, septa: septum, nodule, calcification });
            combinations += 1;
            assert.ok(allowedCategories.has(result.category), "only valid result categories are emitted");
            assert.ok(result.reason.length > 20, "every result explains itself");
            assert.ok(result.logic.length > 0, "every result exposes its rule path");
            if (result.category === "IV") assert.ok(nodule === "acute" || nodule === "obtuseLarge", "IV always requires a qualifying nodule");
          }
        }
      }
    }
  }
}

console.log(`21 targeted tests and ${combinations} combination checks passed.`);
