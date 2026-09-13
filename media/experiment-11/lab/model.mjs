// Mirrors src/design/chorea_shoe_render.py. Illustrative, not a fitted gait model.
function bounded(value, min, max, name) {
  if (!Number.isFinite(value) || value < min || value > max) {
    throw new RangeError(name + ' must be finite and between ' + min + ' and ' + max);
  }
  return value;
}

export function marginModel({flareMm = 39.5, heightM = 1, velocityCms = 20, offsetMm = 0} = {}) {
  bounded(flareMm, 0, 60, 'flareMm');
  bounded(heightM, 0.7, 1.3, 'heightM');
  bounded(velocityCms, 0, 40, 'velocityCms');
  bounded(offsetMm, -30, 30, 'offsetMm');
  const omega = Math.sqrt(9.81 / heightM);
  const baseWidthMm = 95 + 2 * flareMm;
  const extrapolatedMm = offsetMm + velocityCms * 10 / omega;
  return {
    omega, baseWidthMm,
    standardMarginMm: 47.5 - extrapolatedMm,
    conceptMarginMm: baseWidthMm / 2 - extrapolatedMm,
    standardBoundaryCms: (47.5 - offsetMm) * omega / 10,
    conceptBoundaryCms: (baseWidthMm / 2 - offsetMm) * omega / 10,
    extraOffsetMm: flareMm,
  };
}

export function tradeoffModel({flareMm = 39.5, penaltyWeight = 1} = {}) {
  bounded(flareMm, 0, 60, 'flareMm');
  bounded(penaltyWeight, 0.5, 3, 'penaltyWeight');
  const benefit = 0.1 * flareMm;
  const cost = 0.0016 * penaltyWeight * flareMm ** 2;
  return {benefit, cost, net: benefit - cost, peakFlareMm: 0.1 / (0.0032 * penaltyWeight)};
}
