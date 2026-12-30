import tl from '../count.json';
import {session} from '../build/records.json';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

// ANSI 65%, 16 units wide. A newline separates a shifted symbol from its key.
type Key = string | [label: string, units: number];
const layout: Key[][] = [
  ['Esc', '!\n1', '@\n2', '#\n3', '$\n4', '%\n5', '^\n6', '&\n7', '*\n8',
    '(\n9', ')\n0', '_\n-', '+\n=', ['Backspace', 2], 'Del'],
  [['Tab', 1.5], ...'QWERTYUIOP', '{\n[', '}\n]', ['|\n\\', 1.5], 'PgUp'],
  [['Caps', 1.75], ...'ASDFGHJKL', ':\n;', '"\n\'', ['Enter', 2.25], 'PgDn'],
  [['Shift', 2.25], ...'ZXCVBNM', '<\n,', '>\n.', '?\n/', ['Shift', 1.75], '↑', 'End'],
  [['Ctrl', 1.25], ['Super', 1.25], ['Alt', 1.25], [' ', 6.25], 'Alt', 'Fn', 'Ctrl', '←', '↓', '→'],
];
const pitch = 0.39;
const points = 36;

type Surface = {xyz: number[]; rgb: number[]; uv: number[]; indices: number[]};
const surface = (): Surface => ({xyz: [], rgb: [], uv: [], indices: []});

// Stitch horizontal rounded rectangles, moving from the skirt to the crown.
function ring(s: Surface, halfX: number, halfZ: number, radius: number,
  first: boolean, vertex: (x: number, z: number) => void) {
  const start = s.xyz.length / 3;
  for (let i = 0; i < points; i++) {
    const corner = Math.floor(i / 9), step = i % 9;
    const angle = (corner + Math.min(step / 5, 1)) * Math.PI / 2;
    // Six points on the fillet, then three on the side to support the key's dish.
    const edge = 1 - Math.max(0, step - 5) / 2;
    const x = (corner === 0 || corner === 3 ? 1 : -1) * (halfX - radius) * (corner % 2 ? 1 : edge);
    const z = (corner < 2 ? 1 : -1) * (halfZ - radius) * (corner % 2 ? edge : 1);
    vertex(x + radius * Math.cos(angle), z + radius * Math.sin(angle));
    if (!first) {
      const a = start + i, b = start + (i + 1) % points;
      s.indices.push(a - points, a, b - points, b - points, a, b);
    }
  }
}

function solid(parent: THREE.Group, s: Surface, material: THREE.MeshStandardMaterialParameters) {
  const geo = new THREE.BufferGeometry();
  const pos = new THREE.Float32BufferAttribute(s.xyz, 3);
  geo.setAttribute('position', pos);
  geo.setAttribute('color', new THREE.Float32BufferAttribute(s.rgb, 3));
  if (s.uv.length) geo.setAttribute('uv', new THREE.Float32BufferAttribute(s.uv, 2));
  geo.setIndex(s.indices);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({...material, vertexColors: true}));
  mesh.castShadow = mesh.receiveShadow = true;
  parent.add(mesh);
  return pos;
}

function housing(parent: THREE.Group) {
  const shell = surface();
  // Inset, elevation, corner radius and anodized finish. The split at 0.09
  // is the gasket between the base and the upper shell.
  const sections = [
    [0.075, 0, 0.104, 0x14191d], [0.043, 0.014, 0.122, 0x31393c],
    [0.005, 0.044, 0.148, 0x41494e], [0, 0.054, 0.15, 0x41494e],
    [0, 0.084, 0.15, 0x41494e], [0.008, 0.089, 0.146, 0x14191b],
    [0.008, 0.097, 0.146, 0x111516], [0, 0.102, 0.15, 0x697178],
    [0, 0.185, 0.15, 0x454e55], [0.005, 0.194, 0.145, 0x747f85],
    [0.014, 0.2, 0.136, 0x858f95], [0.023, 0.2, 0.127, 0x4a5359],
    [0.119, 0.2, 0.068, 0x4a5359], [0.128, 0.2, 0.059, 0x879196],
    [0.137, 0.192, 0.05, 0x303a40], [0.137, 0.104, 0.05, 0x0f1417],
  ];
  sections.forEach(([inset, y, radius, color], i) => {
    const c = new THREE.Color(color);
    ring(shell, 3.3 - inset, 1.125 - inset, radius, i === 0, (x, z) => {
      shell.xyz.push(x, y, z);
      shell.rgb.push(c.r, c.g, c.b);
    });
  });
  solid(parent, shell, {metalness: 0.78, roughness: 0.32});
  const plate = new THREE.Mesh(new RoundedBoxGeometry(6.37, 0.115, 2.01, 2, 0.036),
    new THREE.MeshStandardMaterial({color: 0x0c1012, roughness: 0.77}));
  plate.position.y = 0.065;
  plate.receiveShadow = true;
  parent.add(plate);
  const light = new THREE.Mesh(new RoundedBoxGeometry(0.117, 0.008, 0.019, 2, 0.004),
    new THREE.MeshStandardMaterial({color: 0x98dcca, emissive: 0x2fb48f, emissiveIntensity: 0.8}));
  light.position.set(2.925, 0.201, -1.053);
  parent.add(light);
}

function legend(ctx: CanvasRenderingContext2D, label: string, width: number) {
  const symbols = label.split('\n');
  const modifier = label.length > 1 && symbols.length === 1;
  const accent = label === 'Esc' || label === 'Enter';
  const arrow = '←↑↓→'.includes(label);
  ctx.fillStyle = label === 'Enter' ? '#43c3a4' : label === 'Esc' ? '#ee8543'
    : modifier || arrow ? '#615f5b' : label === ' ' ? '#42464a' : '#30363e';
  ctx.fillRect(-width / 2, -100, width, 200);
  ctx.fillStyle = accent ? '#112322' : '#f4efdf';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'center';
  ctx.font = '600 ' + (modifier ? 24 : arrow ? 46 : symbols.length > 1 ? 29 : 36) + 'px Arial, sans-serif';
  if (label === 'Enter') {
    ctx.fillText('Enter', -width / 2 + 85, 0);
    ctx.strokeStyle = ctx.fillStyle;
    ctx.lineWidth = 3.5;
    const x = width / 2 - 52;
    ctx.beginPath();
    ctx.moveTo(x, -10); ctx.lineTo(x, 5); ctx.lineTo(x - 29, 5);
    ctx.moveTo(x - 21, -3); ctx.lineTo(x - 29, 5); ctx.lineTo(x - 21, 13);
    ctx.stroke();
  } else if (symbols.length > 1) {
    ctx.fillText(symbols[0], -width / 2 + 48, -18);
    ctx.fillText(symbols[1], -width / 2 + 48, 18);
  } else {
    ctx.fillText(label, modifier || arrow ? 0 : -13, modifier || arrow ? 0 : -12, width - 57);
  }
}

type Switch = {start: number; end: number; depth: number; times: number[]};

/** Adds a desk-scale keyboard. Pass absolute film time in seconds to the returned updater. */
export function keyboard(parent: THREE.Group): (seconds: number) => void {
  housing(parent);
  const canvas = document.createElement('canvas');
  canvas.width = 2048;
  canvas.height = 1024;
  const ctx = canvas.getContext('2d')!;
  const caps = surface();
  const switches = new Map<string, Switch>();
  layout.forEach((row, r) => {
    let left = 0;
    for (const item of row) {
      const [label, units] = typeof item === 'string' ? [item, 1] as const : item;
      const mid = left + units / 2;
      const width = units * pitch / 2 - 0.012;
      const depth = pitch / 2 - 0.012;
      const start = caps.xyz.length;
      const atlasX = mid * 128, atlasY = 102 + r * 204;
      ctx.save();
      ctx.translate(atlasX, atlasY);
      legend(ctx, label, units * 128);
      ctx.restore();
      // Bright edge, shadowed skirt, slight row tilt and a dished PBT touch surface.
      // The long space bar has the reverse curvature for the thumb.
      const vertex = (x: number, z: number, y: number, shade: number) => {
        const tilt = [-0.1, -0.06, -0.015, 0.02, 0.055][r];
        const dish = label === ' ' ? 0.011 - 0.65 * z * z
          : 0.012 * (x / (width - 0.053)) ** 2;
        const crown = Math.max(0, (y - 0.23) / 0.14);
        caps.xyz.push((mid - 8) * pitch + x, y + crown * (tilt * z + dish), (r - 2) * pitch + z);
        caps.rgb.push(shade, shade, shade);
        caps.uv.push((atlasX + x * 128 / pitch) / canvas.width,
          1 - (atlasY + z * 128 / pitch) / canvas.height);
      };
      const profile = [
        [0.008, 0.199, 0.024, 0.18], [0, 0.207, 0.027, 0.25], [0, 0.224, 0.028, 0.42],
        [0.026, 0.335, 0.039, 0.79], [0.032, 0.351, 0.04, 0.91],
        [0.041, 0.363, 0.041, 0.98], [0.052, 0.369, 0.039, 1], [0.061, 0.37, 0.034, 1],
      ];
      profile.forEach(([inset, y, radius, shade], i) => {
        ring(caps, width - inset, depth - inset, radius, i === 0,
          (x, z) => vertex(x, z, y, shade));
      });
      for (const scale of [0.75, 0.5, 0.25]) {
        ring(caps, (width - 0.061) * scale, (depth - 0.061) * scale, 0.034 * scale,
          false, (x, z) => vertex(x, z, 0.37, 1));
      }
      const center = caps.xyz.length / 3;
      vertex(0, 0, 0.37, 1);
      for (let i = 0; i < points; i++) {
        caps.indices.push(center - points + i, center, center - points + (i + 1) % points);
      }
      const key = label.split('\n').pop()!.toLowerCase();
      switches.set(key, {start, end: caps.xyz.length, depth: 0, times: []});
      left += units;
    }
  });
  const atlas = new THREE.CanvasTexture(canvas);
  atlas.colorSpace = THREE.SRGBColorSpace;
  atlas.anisotropy = 8;
  const positions = solid(parent, caps, {map: atlas, roughness: 0.56, metalness: 0});
  positions.setUsage(THREE.DynamicDrawUsage);

  function command(text: string, start: number, end: number, enter: number) {
    [...text].forEach((key, i) => switches.get(key)!.times.push(start + (end - start) * i / (text.length - 1)));
    switches.get('enter')!.times.push(enter);
  }
  command(session.trials[0].command, tl.typeFirst, tl.firstReady, tl.submitFirst);
  command(session.trials[1].command, tl.typeSecond, tl.secondReady, tl.submitSecond);

  // Absolute poses keep shuffled Remotion renders identical to sequential playback.
  return (seconds: number) => {
    positions.clearUpdateRanges();
    for (const [key, sw] of switches) {
      const duration = key === 'enter' ? 0.21 : 0.091;
      let depth = 0;
      for (const time of sw.times) {
        // Reach the bottom at the moment the terminal accepts the character.
        const phase = (seconds - time) / duration + 0.5 ** (1 / 0.7);
        if (phase >= 0 && phase <= 1) {
          depth = Math.max(depth, 0.071 * Math.sin(Math.PI * phase ** 0.7) ** 2);
        }
      }
      if (depth === sw.depth) continue;
      for (let j = sw.start + 1; j < sw.end; j += 3) positions.array[j] = caps.xyz[j] - depth;
      sw.depth = depth;
      positions.addUpdateRange(sw.start, sw.end - sw.start);
      positions.needsUpdate = true;
    }
  };
}
