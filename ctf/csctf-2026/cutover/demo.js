// Cutover (CSCTF 2026): a small model of the two bugs. This is my own code, not the challenge's.
//   node demo.js
"use strict";

// --- Bug 1: the gateway and the engine read the same number differently.
const CAP = 1000000;
function gateway(body) {
  const digits = /"amount":(\d+)[,}]/.exec(body); // understands plain integers only
  if (!digits) return "defer"; // "not sure, let the engine decide"
  return Number(digits[1]) > CAP ? "reject" : "accept";
}
for (const amount of ["36700000", "3.67e7", "367e5", "36700000.0"]) {
  const body = `{"amount":${amount}}`;
  console.log(amount.padEnd(11), gateway(body).padEnd(7), JSON.parse(body).amount);
}

// --- Bug 2: a reference that is not an index reaches Array.prototype.
function parse(text) {
  const nodes = JSON.parse(text); // a flat list; strings inside objects refer to other nodes
  const resolve = (value) => {
    const node = nodes[value]; // "2" is an index, but "__proto__" is a property
    return typeof node === "object" ? node : value;
  };
  return Object.fromEntries(Object.entries(nodes[0]).map(([k, v]) => [k, resolve(v)]));
}
function merge(target, source) {
  for (const key of Object.keys(source)) target[key] = source[key];
  return target;
}
function allowed(action) {
  const grants = []; // an array used as a dictionary
  grants["VIEW"] = true;
  return grants[action] === true;
}

console.log("RECALL before:", allowed("RECALL"));
const manifest = parse('[{"basis":"__proto__","hints":"1"},{"RECALL":true}]');
merge(manifest.basis, manifest.hints); // writes to the prototype of every array
console.log("RECALL after: ", allowed("RECALL"));
