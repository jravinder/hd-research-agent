import * as THREE from './vendor/three/build/three.module.min.js';
import { OrbitControls } from './vendor/three/examples/jsm/controls/OrbitControls.js';

// Illustration coordinates are millimetres, not a last, a fit model, or validated CAD.
const BASE_WIDTH = 95;
const DEFAULT_FLARE = 10;
const PARTS = ['base', 'upper', 'heel', 'strap', 'outsole'];
const VIEWS = {
  perspective: [0.8, 0.7, 1.25],
  side: [0, 0.06, 1],
  top: [0, 1, 0.001],
  exploded: [0.65, 0.6, 1.25],
  section: [0.25, 0.22, 1],
};
const EXPLODE = { outsole: 0, base: 25, upper: 70, heel: 106, strap: 126 };
const PROFILE = [
  [-126, 0.4, 7], [-120, 25, 40], [-106, 34, 57],
  [-80, 37, 65], [-52, 37, 59], [-25, 39, 48],
  [0, 43, 36], [35, 45, 23], [78, 42, 19],
  [110, 30, 16], [125, 0.4, 2],
];
const clamp = THREE.MathUtils.clamp;

function profile(x) {
  const i = Math.max(0, PROFILE.findIndex((row) => row[0] >= x) - 1);
  const a = PROFILE[i];
  const b = PROFILE[i + 1];
  const t = clamp((x - a[0]) / (b[0] - a[0]), 0, 1);
  const previous = PROFILE[Math.max(0, i - 1)];
  const next = PROFILE[Math.min(PROFILE.length - 1, i + 2)];
  return [1, 2].map((axis) => {
    const span = b[0] - a[0];
    const startSlope = (b[axis] - previous[axis]) / (b[0] - previous[0]);
    const endSlope = (next[axis] - a[axis]) / (next[0] - a[0]);
    return Math.max(0.4, (2 * t ** 3 - 3 * t ** 2 + 1) * a[axis]
      + (t ** 3 - 2 * t ** 2 + t) * span * startSlope
      + (-2 * t ** 3 + 3 * t ** 2) * b[axis] + (t ** 3 - t ** 2) * span * endSlope);
  });
}

function upperPoint(x, angle, offset = 0) {
  const [width, height] = profile(x);
  const rocker = 5 * Math.pow(Math.max(0, x) / 125, 3);
  return new THREE.Vector3(x, 27 + rocker + height * Math.pow(Math.max(0, Math.sin(angle)), 0.85) + offset,
    width * Math.cos(angle));
}

function surface(rows, columns, point) {
  const positions = [];
  const uvs = [];
  const indices = [];
  for (let i = 0; i <= rows; i += 1) {
    for (let j = 0; j <= columns; j += 1) {
      const p = point(i / rows, j / columns);
      positions.push(p.x, p.y, p.z);
      uvs.push(i / rows, j / columns);
      if (i < rows && j < columns) {
        const a = i * (columns + 1) + j;
        const b = a + columns + 1;
        indices.push(a, b, a + 1, b, b + 1, a + 1);
      }
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

const outline = new THREE.CatmullRomCurve3([
  [-135, 0], [-124, -28], [-99, -35], [-56, -37], [-17, -40],
  [30, -47], [80, -44], [117, -30], [135, 0], [117, 31],
  [80, 45], [29, 47], [-17, 38], [-64, 34], [-111, 30],
].map(([x, z]) => new THREE.Vector3(x, 0, z)), true, 'centripetal');
const outlinePoints = outline.getPoints(128);
const outlineBounds = new THREE.Box3().setFromPoints(outlinePoints);
const outlineCenter = outlineBounds.getCenter(new THREE.Vector3());
const outlineSize = outlineBounds.getSize(new THREE.Vector3());
// Normalize the sampled perimeter so the longest/widest axes really are 270 / 95.
outlinePoints.forEach((p) => {
  p.x = (p.x - outlineCenter.x) * 270 / outlineSize.x;
  p.z = (p.z - outlineCenter.z) * BASE_WIDTH / outlineSize.z;
});

/**
 * Mount an illustrative, locally vendored product scene into a sized host.
 * The parent owns UI, dimensions, status announcements and data-viewer-state.
 * setFlare accepts finite 0..60 mm/side; reset restores all defaults, without callbacks.
 * zoomBy scales the current zoom within 0.7..2.5 without changing camera framing.
 * onReady fires after the first successful visible render (and after restoration).
 */
export function createScene(host, { onSelect, onReady, onError, reducedMotion = false } = {}) {
  if (!host || typeof host.appendChild !== 'function') throw new TypeError('A scene host is required.');
  const doc = host.ownerDocument;
  const win = doc.defaultView;
  const media = win.matchMedia?.('(prefers-reduced-motion: reduce)');
  const state = { view: 'perspective', compare: false, flare: DEFAULT_FLARE, selected: null, focusedPart: null, spin: false };
  const resources = { instances: new Set(), geometries: new Set(), materials: new Set(), textures: new Set() };
  const listeners = [];
  let renderer, canvas, controls, concept, standard, resizeObserver, intersectionObserver;
  let width = 0, height = 0, frame = 0, lastTime = 0;
  let disposed = false, failed = false, lost = false, ready = false, dragging = false;
  let inView = true, pointerDown = null;
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-200, 200, 140, -140, 1, 3000);
  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  const background = 0xf3f4f3;
  const motionReduced = () => Boolean(reducedMotion || media?.matches);
  const active = () => !disposed && !failed && !lost && !doc.hidden && inView && width > 0 && height > 0;
  const keep = (geometry) => { resources.geometries.add(geometry); return geometry; };
  const material = (options) => {
    const value = new THREE.MeshStandardMaterial({ roughness: 0.8, side: THREE.DoubleSide, ...options });
    resources.materials.add(value);
    return value;
  };
  const listen = (target, event, callback, options) => {
    target.addEventListener(event, callback, options);
    listeners.push(() => target.removeEventListener(event, callback, options));
  };
  const notifyError = (message, code) => {
    const error = message instanceof Error ? message : new Error(message);
    error.code = code;
    onError?.(error);
  };

  function mesh(group, geometry, mat) {
    const object = new THREE.Mesh(keep(geometry), mat);
    object.castShadow = true;
    object.receiveShadow = true;
    object.userData.partId = group.userData.partId;
    group.add(object);
    return object;
  }

  function tube(group, points, radius, mat, closed = false) {
    return mesh(group, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points, closed),
      Math.min(160, Math.max(24, points.length * 2)), radius, 5, closed), mat);
  }

  function makeFabric() {
    const size = 64;
    const pixels = new Uint8Array(size * size * 4);
    for (let y = 0; y < size; y += 1) {
      for (let x = 0; x < size; x += 1) {
        const i = (y * size + x) * 4;
        const value = 160 + ((x * 13 + y * 7) % 7) * 4 + ((x + y) % 4 < 2 ? 30 : 0);
        pixels.set([value, value, value, 255], i);
      }
    }
    const texture = new THREE.DataTexture(pixels, size, size, THREE.RGBAFormat);
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.repeat.set(28, 8);
    texture.magFilter = THREE.LinearFilter;
    texture.needsUpdate = true;
    resources.textures.add(texture);
    return texture;
  }

  let fabric;
  function makeShoe(comparison = false) {
    const root = new THREE.Group();
    root.name = comparison ? 'standard-shoe-95mm' : 'concept-shoe';
    const groups = Object.fromEntries(PARTS.map((id) => {
      const group = new THREE.Group();
      group.name = id;
      group.userData.partId = id;
      root.add(group);
      return [id, group];
    }));
    const mats = {
      upper: material({ color: comparison ? 0xc5c9ca : 0xf1eee8, bumpMap: fabric, bumpScale: 0.28 }),
      panel: material({ color: comparison ? 0xb5babb : 0xd8d8d0, bumpMap: fabric, bumpScale: 0.18 }),
      strap: material({ color: comparison ? 0xb5babb : 0xd8d8d0, bumpMap: fabric, bumpScale: 0.18 }),
      sole: material({ color: comparison ? 0xaab1b2 : 0xc8982e, roughness: 0.66 }),
      rim: material({ color: comparison ? 0xc6cccc : 0xf7d580, roughness: 0.65 }),
      rubber: material({ color: 0x353b3d, roughness: 0.96 }),
      lining: material({ color: 0x596062, roughness: 1, bumpMap: fabric, bumpScale: 0.15 }),
      coral: material({ color: comparison ? 0x858f93 : 0xe87872, roughness: 0.64 }),
      stitch: material({ color: comparison ? 0xe4e6e3 : 0xffffff }),
      buckle: material({ color: comparison ? 0x8f9697 : 0xae7d27, metalness: 0.5, roughness: 0.42 }),
    };
    const shoe = { root, groups, mats, soleMeshes: [], fastenings: [], width: BASE_WIDTH };

    for (const side of [1, -1]) {
      const shell = surface(128, 28, (u, v) => {
        const x = -126 + 251 * u;
        const [w] = profile(x);
        const opening = 24 * Math.sqrt(Math.max(0, 1 - ((x + 79) / 35) ** 2));
        const limit = Math.acos(clamp(opening / w, 0, 1));
        return upperPoint(x, side === 1 ? v * limit : Math.PI - v * limit);
      });
      // The two half-surfaces share a smooth roof normal outside the collar opening.
      const normals = shell.getAttribute('normal');
      const positions = shell.getAttribute('position');
      for (let row = 0; row <= 128; row += 1) {
        const index = row * 29 + 28;
        const x = positions.getX(index);
        if (Math.abs(x + 79) >= 35) {
          const slope = upperPoint(Math.min(125, x + 0.1), Math.PI / 2).y
            - upperPoint(Math.max(-126, x - 0.1), Math.PI / 2).y;
          const normal = new THREE.Vector3(-slope / 0.2, 1, 0).normalize();
          normals.setXYZ(index, normal.x * side, normal.y * side, 0);
        }
      }
      mesh(groups.upper, shell, mats.upper);

      mesh(groups.upper, surface(64, 8, (u, v) => {
        const x = -108 + u * 201;
        const a = 0.12 + v * (0.34 + 0.09 * Math.sin(u * Math.PI));
        return upperPoint(x, side === 1 ? a : Math.PI - a, 0.5);
      }), mats.panel);
      for (const a of [0.13, 0.48]) {
        const seam = Array.from({ length: 55 }, (_, i) => upperPoint(-108 + i * 201 / 54,
          side === 1 ? a : Math.PI - a, 0.9));
        tube(groups.upper, seam, 0.48, mats.stitch);
      }
      const stitchPositions = [];
      for (let i = 0; i < 58; i += 1) {
        for (const dx of [0, 1.4]) {
          const p = upperPoint(-103 + i * 3.2 + dx, side === 1 ? 0.21 : Math.PI - 0.21, 1);
          stitchPositions.push(p.x, p.y, p.z);
        }
      }
      const stitchGeometry = keep(new THREE.BufferGeometry());
      stitchGeometry.setAttribute('position', new THREE.Float32BufferAttribute(stitchPositions, 3));
      const stitchMaterial = new THREE.LineBasicMaterial({ color: 0xfafaf6 });
      resources.materials.add(stitchMaterial);
      groups.upper.add(new THREE.LineSegments(stitchGeometry, stitchMaterial));
    }

    const collar = Array.from({ length: 96 }, (_, i) => {
      const angle = i * Math.PI * 2 / 96;
      const x = -79 + 35 * Math.cos(angle);
      const z = 24 * Math.sin(angle);
      return upperPoint(x, Math.acos(z / profile(x)[0]), 0.4);
    });
    tube(groups.upper, collar, 3.3, mats.panel, true);
    mesh(groups.upper, surface(96, 8, (u, v) => {
      const index = Math.min(95, Math.floor(u * 96));
      const p = collar[index];
      return new THREE.Vector3(-79 + (p.x + 79) * (1 - 0.1 * v), p.y - 29 * v, p.z * (1 - 0.1 * v));
    }), mats.lining);
    const footbed = mesh(groups.upper, new THREE.SphereGeometry(1, 36, 16), mats.lining);
    footbed.position.set(-78, 48, 0);
    footbed.scale.set(34, 2, 23);

    const toeSeam = Array.from({ length: 45 }, (_, i) => {
      const angle = i * Math.PI / 44;
      return upperPoint(77 + Math.sin(angle) * 10, angle, 0.7);
    });
    tube(groups.upper, toeSeam, 0.6, mats.panel);
    mesh(groups.upper, surface(24, 18, (u, v) => {
      const x = -45 + 84 * u;
      return upperPoint(x, Math.PI / 2 + (v - 0.5) * 0.82, 1.5);
    }), mats.lining);

    mesh(groups.heel, surface(48, 12, (u, v) => {
      const a = -Math.PI / 2 + u * Math.PI;
      return new THREE.Vector3(-88 - 39 * Math.cos(a) - v * 1.2,
        29 + v * (39 - 10 * Math.abs(Math.sin(a))), (37.5 + 2 * v) * Math.sin(a));
    }), mats.coral);
    for (const v of [0.1, 0.85]) {
      tube(groups.heel, Array.from({ length: 41 }, (_, i) => {
        const a = -Math.PI / 2 + i * Math.PI / 40;
        return new THREE.Vector3(-89 - 39 * Math.cos(a) - v, 29 + v * (39 - 10 * Math.abs(Math.sin(a))),
          (38 + 2 * v) * Math.sin(a));
      }), 0.55, mats.stitch);
    }
    tube(groups.heel, [new THREE.Vector3(-122, 65, -8), new THREE.Vector3(-129, 93, -8),
      new THREE.Vector3(-129, 98, 8), new THREE.Vector3(-122, 65, 8)], 2.5, mats.coral);

    for (const [x, bandWidth] of [[-26, 28], [12, 24]]) {
      const hinge = new THREE.Group();
      hinge.position.copy(upperPoint(x, Math.PI - 0.12, 4));
      const band = new THREE.Group();
      band.userData.partId = 'strap';
      band.position.copy(hinge.position).negate();
      hinge.add(band);
      groups.strap.add(hinge);
      shoe.fastenings.push(hinge);
      mesh(band, surface(12, 48, (u, v) =>
        upperPoint(x + (u - 0.5) * bandWidth, 0.12 + v * (Math.PI - 0.24), 4)), mats.strap);
      for (const edge of [-1, 1]) {
        tube(band, Array.from({ length: 41 }, (_, i) =>
          upperPoint(x + edge * (bandWidth / 2 - 1.3), 0.12 + i * (Math.PI - 0.24) / 40, 4.6)),
        0.55, mats.stitch);
      }
      const buckle = upperPoint(x, 0.32, 6);
      tube(band, [
        new THREE.Vector3(buckle.x - bandWidth / 2 - 1, buckle.y - 5, buckle.z + 1),
        new THREE.Vector3(buckle.x + bandWidth / 2 + 1, buckle.y - 5, buckle.z + 1),
        new THREE.Vector3(buckle.x + bandWidth / 2 + 1, buckle.y + 6, buckle.z - 1),
        new THREE.Vector3(buckle.x - bandWidth / 2 - 1, buckle.y + 6, buckle.z - 1),
      ], 1.35, mats.buckle, true);
      tube(band, [
        new THREE.Vector3(x - 7, buckle.y, buckle.z + 1),
        new THREE.Vector3(x - 9, buckle.y - 3, buckle.z + 18),
        new THREE.Vector3(x + 9, buckle.y - 3, buckle.z + 18),
        new THREE.Vector3(x + 7, buckle.y, buckle.z + 1),
      ], 2.2, mats.coral, true);
    }

    scene.add(root);
    updateSole(shoe, comparison ? 0 : state.flare);
    return shoe;
  }

  function updateSole(shoe, flare) {
    for (const object of shoe.soleMeshes) {
      object.removeFromParent();
      if (object.isInstancedMesh) {
        object.dispose();
        resources.instances.delete(object);
      }
      object.geometry.dispose();
      resources.geometries.delete(object.geometry);
    }
    shoe.soleMeshes = [];
    shoe.width = BASE_WIDTH + 2 * flare;
    shoe.root.userData.dimensions = { length: 270, width: shoe.width, baseline: BASE_WIDTH, flarePerSide: flare };
    const loft = (group, rings, mat) => {
      const vertices = [];
      const indices = [];
      const n = outlinePoints.length - 1;
      for (const [y, xScale, flareFraction] of rings) {
        const widthScale = (BASE_WIDTH + 2 * flare * flareFraction) / BASE_WIDTH;
        for (let j = 0; j < n; j += 1) {
          const p = outlinePoints[j];
          const rise = 4 * Math.pow(Math.max(0, p.x) / 135, 4);
          vertices.push(p.x * xScale, y + rise, p.z * widthScale);
        }
      }
      for (let i = 0; i < rings.length - 1; i += 1) {
        for (let j = 0; j < n; j += 1) {
          const a = i * n + j, b = i * n + (j + 1) % n;
          indices.push(a, a + n, b, b, a + n, b + n);
        }
      }
      for (const [ring, reverse] of [[0, true], [rings.length - 1, false]]) {
        const center = vertices.length / 3;
        vertices.push(0, rings[ring][0], 0);
        for (let j = 0; j < n; j += 1) {
          const a = ring * n + j, b = ring * n + (j + 1) % n;
          indices.push(center, reverse ? a : b, reverse ? b : a);
        }
      }
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
      geometry.setIndex(indices);
      geometry.computeVertexNormals();
      const value = mesh(group, geometry, mat);
      shoe.soleMeshes.push(value);
    };
    loft(shoe.groups.base, [[7, 0.98, 0.95], [9, 1, 1], [12, 1, 1],
      [17, 0.98, 0.86], [24, 0.95, 0.15], [27, 0.94, 0]], shoe.mats.sole);
    loft(shoe.groups.base, [[25, 0.935, 0], [27.8, 0.938, 0], [29, 0.93, 0]], shoe.mats.rim);
    loft(shoe.groups.outsole, [[2.5, 0.96, 0.91], [4.5, 0.983, 0.96], [7.5, 0.985, 0.96]], shoe.mats.rubber);

    // Illustrative connected cells, not a stiffness or printability simulation.
    for (const [start, end, pitch] of [[-108, -36, 18], [0, 108, 12]]) {
      for (let x = start; x < end; x += pitch) {
        for (const z of [-16, 0, 16]) {
          const rise = 4 * Math.pow(Math.max(0, x) / 135, 4);
          const points = [[x, 8 + rise, z], [x + pitch / 2, 25 + rise, z],
            [x + pitch, 8 + rise, z]].map(p => new THREE.Vector3(...p));
          const cell = tube(shoe.groups.base, points, 1.2, shoe.mats.rim);
          cell.userData.lattice = true;
          cell.visible = state.view === 'section';
          shoe.soleMeshes.push(cell);
        }
      }
    }

    const treadGeometry = keep(new THREE.BoxGeometry(8.5, 3.3, 1));
    const count = 15 * 2;
    const tread = new THREE.InstancedMesh(treadGeometry, shoe.mats.rubber, count);
    resources.instances.add(tread);
    const transform = new THREE.Object3D();
    for (let i = 0; i < 15; i += 1) {
      const x = -113 + i * 16;
      const edges = [];
      for (const sampleX of [x - 6, x + 6]) {
        for (let j = 0; j < outlinePoints.length - 1; j += 1) {
          const a = outlinePoints[j], b = outlinePoints[j + 1];
          if ((a.x <= sampleX && b.x > sampleX) || (b.x <= sampleX && a.x > sampleX)) {
            edges.push(Math.abs(THREE.MathUtils.lerp(a.z, b.z, (sampleX - a.x) / (b.x - a.x))));
          }
        }
      }
      const halfWidth = Math.min(...edges) * shoe.width / BASE_WIDTH * 0.94;
      for (let side = 0; side < 2; side += 1) {
        transform.position.set(x, 1.7 + 4 * Math.pow(Math.max(0, x) / 135, 4), (side ? 1 : -1) * halfWidth * 0.5);
        transform.scale.set(1, 1, Math.max(4, halfWidth * 0.73));
        transform.rotation.y = (side ? 1 : -1) * 0.12;
        transform.updateMatrix();
        tread.setMatrixAt(i * 2 + side, transform.matrix);
      }
    }
    tread.userData.partId = 'outsole';
    tread.castShadow = tread.receiveShadow = true;
    shoe.groups.outsole.add(tread);
    shoe.soleMeshes.push(tread);
  }

  function applySelection() {
    for (const shoe of [concept, standard].filter(Boolean)) {
      for (const id of PARTS) {
        shoe.groups[id].traverse((object) => {
          if (!object.material?.emissive) return;
          // Materials shared by seams/rims stay neutral; only each part's main material is emphasized.
          const primary = { base: shoe.mats.sole, upper: shoe.mats.upper, heel: shoe.mats.coral,
            strap: shoe.mats.strap, outsole: shoe.mats.rubber }[id];
          if (object.material === primary) {
            primary.emissive.setHex(state.selected === id ? 0x73551f : 0x000000);
            primary.emissiveIntensity = state.selected === id ? 0.18 : 0;
          }
        });
      }
    }
  }

  function arrange() {
    const direction = new THREE.Vector3(...VIEWS[state.view]).normalize();
    const right = new THREE.Vector3(direction.z, 0, -direction.x).normalize();
    for (const [index, shoe] of [concept, standard].entries()) {
      if (!shoe) continue;
      shoe.root.visible = index === 0 || state.compare;
      shoe.root.position.copy(right).multiplyScalar(state.compare ? (index === 0 ? -178 : 178) : 0);
      const section = state.view === 'section';
      const plane = new THREE.Plane(new THREE.Vector3(0, 0, -1), shoe.root.position.z);
      shoe.root.traverse(object => {
        if (object.userData.lattice) object.visible = section;
        if (object.material) {
          object.material.clippingPlanes = section ? [plane] : [];
          object.material.clipShadows = true;
          object.material.needsUpdate = true;
        }
      });
      shoe.fastenings.forEach(hinge => { hinge.rotation.x = state.openFastening ? -1.1 : 0; });
      for (const id of PARTS) shoe.groups[id].position.y = state.view === 'exploded' ? EXPLODE[id] : 0;
      const inspect = state.view === 'exploded';
      for (const mat of [shoe.mats.upper, shoe.mats.coral]) {
        mat.transparent = inspect;
        mat.opacity = inspect ? 0.72 : 1;
        mat.depthWrite = !inspect;
        mat.needsUpdate = true;
      }
    }
    fitCamera(true);
  }

  function fitCamera(preset = false) {
    if (!concept || !width || !height) return;
    const bounds = new THREE.Box3();
    const shoeBounds = [];
    for (const shoe of [concept, standard].filter((s) => s?.root.visible)) {
      shoe.root.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(state.focusedPart ? shoe.groups[state.focusedPart] : shoe.root);
      if (state.spin) {
        const radius = Math.hypot(137, shoe.width / 2 + 8);
        box.min.x = shoe.root.position.x - radius;
        box.max.x = shoe.root.position.x + radius;
        box.min.z = shoe.root.position.z - radius;
        box.max.z = shoe.root.position.z + radius;
      }
      bounds.union(box);
      shoeBounds.push(box);
    }
    const center = bounds.getCenter(new THREE.Vector3());
    const focusDirection = state.focusedPart === 'heel' ? [-1, 0.45, 1]
      : state.focusedPart === 'strap' ? [0.1, 1, 1]
      : ['base', 'outsole'].includes(state.focusedPart) ? [0.2, 0.25, 1] : VIEWS.perspective;
    const direction = preset ? new THREE.Vector3(...(state.focusedPart ? focusDirection : VIEWS[state.view])).normalize()
      : camera.position.clone().sub(controls.target).normalize();
    camera.position.copy(center).addScaledVector(direction, 900);
    camera.up.set(0, 1, 0);
    camera.lookAt(center);
    camera.updateMatrixWorld(true);
    let horizontal = 0, vertical = 0;
    for (const box of shoeBounds) {
      for (const x of [box.min.x, box.max.x]) {
        for (const y of [box.min.y, box.max.y]) {
          for (const z of [box.min.z, box.max.z]) {
            const p = new THREE.Vector3(x, y, z).applyMatrix4(camera.matrixWorldInverse);
            horizontal = Math.max(horizontal, Math.abs(p.x));
            vertical = Math.max(vertical, Math.abs(p.y));
          }
        }
      }
    }
    const aspect = width / height;
    const halfHeight = Math.max(vertical, horizontal / aspect) * 1.1 + 3;
    camera.left = -halfHeight * aspect;
    camera.right = halfHeight * aspect;
    camera.top = halfHeight;
    camera.bottom = -halfHeight;
    camera.zoom = 1;
    camera.updateProjectionMatrix();
    controls.target.copy(center);
    controls.update();
    requestRender();
  }

  function requestRender() {
    if (!frame && active()) frame = win.requestAnimationFrame(render);
  }

  function render(time) {
    frame = 0;
    if (!active()) { lastTime = 0; return; }
    if (state.spin && !motionReduced() && !dragging) {
      const delta = lastTime ? Math.min((time - lastTime) / 1000, 0.05) : 0;
      concept.root.rotation.y += delta * 0.24;
      if (standard) standard.root.rotation.copy(concept.root.rotation);
    }
    lastTime = time;
    try {
      renderer.render(scene, camera);
    } catch (error) {
      failed = true;
      notifyError(error, 'render-failed');
      return;
    }
    if (!ready && !renderer.getContext().isContextLost()) {
      ready = true;
      onReady?.();
    }
    if (state.spin && !motionReduced() && !dragging) requestRender();
  }

  function visibilityChanged() {
    if (!active()) {
      win.cancelAnimationFrame(frame);
      frame = 0;
      lastTime = 0;
    } else requestRender();
  }

  function resize() {
    if (disposed || failed) return;
    const box = host.getBoundingClientRect();
    const w = Math.round(box.width), h = Math.round(box.height);
    if (w === width && h === height && renderer.getPixelRatio() === Math.min(win.devicePixelRatio || 1, 2)) return;
    width = w;
    height = h;
    if (!width || !height) { visibilityChanged(); return; }
    renderer.setPixelRatio(Math.min(win.devicePixelRatio || 1, 2));
    renderer.setSize(width, height, false);
    fitCamera();
  }

  function hit(event) {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return null;
    pointer.set((event.clientX - rect.left) / rect.width * 2 - 1, -(event.clientY - rect.top) / rect.height * 2 + 1);
    scene.updateMatrixWorld(true);
    raycaster.setFromCamera(pointer, camera);
    const roots = [concept.root];
    if (state.compare && standard) roots.push(standard.root);
    const match = raycaster.intersectObjects(roots, true).find((entry) => entry.object.visible
      && entry.object.userData.partId
      && !(entry.object.material?.clippingPlanes || []).some(plane => plane.distanceToPoint(entry.point) < 0));
    return match?.object.userData.partId || null;
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    win.cancelAnimationFrame(frame);
    frame = 0;
    resizeObserver?.disconnect();
    intersectionObserver?.disconnect();
    listeners.splice(0).forEach((remove) => remove());
    controls?.dispose();
    for (const values of Object.values(resources)) {
      for (const value of values) value.dispose();
      values.clear();
    }
    scene.traverse((object) => object.shadow?.dispose());
    renderer?.dispose();
    renderer?.forceContextLoss();
    canvas?.remove();
    scene.clear();
  }

  const api = {
    setView(name) {
      if (disposed || failed || !Object.hasOwn(VIEWS, name)) return;
      state.view = name;
      state.focusedPart = null;
      state.spin = false;
      lastTime = 0;
      for (const shoe of [concept, standard].filter(Boolean)) shoe.root.rotation.set(0, 0, 0);
      arrange();
    },
    setCompare(value) {
      if (disposed || failed) return;
      state.compare = Boolean(value);
      state.focusedPart = null;
      if (state.compare && !standard) standard = makeShoe(true);
      if (standard) standard.root.rotation.copy(concept.root.rotation);
      applySelection();
      arrange();
    },
    setFlare(value) {
      if (disposed || failed || typeof value !== 'number' || !Number.isFinite(value)) return;
      const next = clamp(value, 0, 60);
      if (next === state.flare) return;
      state.flare = next;
      updateSole(concept, next);
      fitCamera();
    },
    selectPart(id) {
      if (disposed || failed || (id !== null && !PARTS.includes(id))) return;
      state.selected = id;
      applySelection();
      if (state.focusedPart) { state.focusedPart = id; fitCamera(true); }
      requestRender();
    },
    focusPart(id) {
      if (disposed || failed || (id !== null && !PARTS.includes(id))) return;
      state.focusedPart = id;
      state.spin = false;
      lastTime = 0;
      fitCamera(true);
    },
    setSpin(value) {
      if (disposed || failed) return;
      state.spin = Boolean(value) && !motionReduced() && state.view !== 'section';
      if (state.spin) state.focusedPart = null;
      lastTime = 0;
      fitCamera();
    },
    setOpenFastening(value) {
      if (disposed || failed) return;
      state.openFastening = Boolean(value);
      arrange();
    },
    zoomBy(factor) {
      if (disposed || failed || typeof factor !== 'number' || !Number.isFinite(factor) || factor <= 0) return;
      camera.zoom = clamp(camera.zoom * factor, 0.7, 2.5);
      camera.updateProjectionMatrix();
      controls.update();
      requestRender();
    },
    reset() {
      if (disposed || failed) return;
      Object.assign(state, { view: 'perspective', compare: false, flare: DEFAULT_FLARE, selected: null, focusedPart: null, spin: false, openFastening: false });
      for (const shoe of [concept, standard].filter(Boolean)) shoe.root.rotation.set(0, 0, 0);
      updateSole(concept, DEFAULT_FLARE);
      applySelection();
      arrange();
    },
    dispose,
  };

  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'low-power' });
    renderer.localClippingEnabled = true;
    canvas = renderer.domElement;
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label', 'Illustrative shoe concept, not a validated design or device');
    canvas.tabIndex = 0;
    Object.assign(canvas.style, { display: 'block', width: '100%', height: '100%', cursor: 'grab' });
    scene.background = new THREE.Color(background);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    host.appendChild(canvas);

    // A single shadow-casting key light keeps the neutral product scene inexpensive.
    scene.add(new THREE.HemisphereLight(0xffffff, 0xa6abad, 2));
    const key = new THREE.DirectionalLight(0xfff8ec, 3.3);
    key.position.set(-180, 430, 220);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    Object.assign(key.shadow.camera, { left: -600, right: 600, top: 600, bottom: -600, near: 1, far: 1300 });
    key.shadow.normalBias = 1.1;
    key.shadow.bias = -0.0002;
    key.shadow.radius = 3;
    scene.add(key);
    const fill = new THREE.DirectionalLight(0xe5efff, 1.5);
    fill.position.set(160, 180, -250);
    scene.add(fill);
    const floorMaterial = material({ color: background, roughness: 1 });
    const floor = mesh(scene, new THREE.PlaneGeometry(10000, 10000), floorMaterial);
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = -0.2;
    floor.castShadow = false;

    fabric = makeFabric();
    concept = makeShoe();
    controls = new OrbitControls(camera, canvas);
    controls.enableDamping = false;
    controls.enablePan = false;
    controls.minPolarAngle = 0.001;
    controls.maxPolarAngle = Math.PI / 2 - 0.03;
    controls.minZoom = 0.7;
    controls.maxZoom = 2.5;
    controls.rotateSpeed = 0.65;
    controls.zoomSpeed = 0.65;
    controls.touches.ONE = THREE.TOUCH.ROTATE;
    controls.touches.TWO = THREE.TOUCH.DOLLY_ROTATE;
    // Native vertical page scroll wins on touch; horizontal drag still inspects the shoe.
    canvas.style.touchAction = 'pan-y';
    listen(controls, 'change', requestRender);
    listen(controls, 'start', () => { dragging = true; });
    listen(controls, 'end', () => { dragging = false; lastTime = 0; requestRender(); });
    listen(canvas, 'wheel', (event) => {
      if (doc.activeElement !== canvas && !event.ctrlKey) event.stopImmediatePropagation();
    }, { capture: true, passive: true });
    listen(canvas, 'pointerdown', (event) => {
      if (!event.isPrimary || event.button !== 0) { pointerDown = null; return; }
      pointerDown = { x: event.clientX, y: event.clientY, time: win.performance.now(), id: event.pointerId };
      if (event.pointerType === 'mouse') canvas.focus({ preventScroll: true });
    });
    listen(canvas, 'pointermove', (event) => {
      if (pointerDown && Math.hypot(event.clientX - pointerDown.x, event.clientY - pointerDown.y) > 7) pointerDown = null;
      if (event.pointerType === 'mouse' && !dragging) canvas.style.cursor = hit(event) ? 'pointer' : 'grab';
    }, { passive: true });
    listen(canvas, 'pointercancel', () => { pointerDown = null; });
    listen(canvas, 'pointerup', (event) => {
      const down = pointerDown;
      pointerDown = null;
      if (!down || down.id !== event.pointerId || win.performance.now() - down.time > 600) return;
      if (Math.hypot(event.clientX - down.x, event.clientY - down.y) > 7) return;
      const id = hit(event);
      if (id) { api.selectPart(id); onSelect?.(id); }
    });
    listen(canvas, 'webglcontextlost', (event) => {
      event.preventDefault();
      lost = true;
      ready = false;
      visibilityChanged();
      notifyError('The 3D graphics context was lost. A static fallback can be shown while it recovers.', 'context-lost');
    });
    listen(canvas, 'webglcontextrestored', () => {
      lost = false;
      lastTime = 0;
      renderer.shadowMap.needsUpdate = true;
      requestRender();
    });
    listen(doc, 'visibilitychange', visibilityChanged);
    listen(win, 'resize', resize);
    if (media?.addEventListener) listen(media, 'change', () => {
      if (motionReduced()) state.spin = false;
      requestRender();
    });
    if (win.ResizeObserver) {
      resizeObserver = new win.ResizeObserver(resize);
      resizeObserver.observe(host);
    }
    if (win.IntersectionObserver) {
      inView = false;
      intersectionObserver = new win.IntersectionObserver((entries) => {
        inView = entries.some((entry) => entry.isIntersecting);
        visibilityChanged();
      }, { threshold: 0 });
      intersectionObserver.observe(host);
    }
    resize();
    arrange();
  } catch (error) {
    failed = true;
    dispose();
    notifyError(error, 'initialization-failed');
  }
  return api;
}
