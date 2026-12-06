import { createRequire } from "module";
import { readFileSync } from "fs";
const H = new URL(".", import.meta.url).pathname;
const DR = createRequire(import.meta.url)(H + "draco/draco_wasm_wrapper.js");
const m = n => { throw n };

async function c(b) {
  if (b.subarray(0, 13).toString() !== "version 7.00\n") m(28);
  const v = new DataView(b.buffer, b.byteOffset, b.byteLength);
  let r = null, L = null, t = 0, q = 0;
  for (let o = 13; o + 16 <= b.length; ) {
    const n = b.subarray(o, o + 8).toString().replace(/\0+$/, "");
    const w = v.getUint32(o + 8, true), z = v.getUint32(o + 12, true), d = o + 16;
    if (n === "COREMESH") {
      if (w !== 2) m(29);
      r = b.subarray(d + 4, d + 4 + v.getUint32(d, true));
    } else if (n === "LODS" && w === 1) {
      t = v.getUint16(d, true); q = b[d + 2];
      const k = v.getUint32(d + 3, true);
      L = Array.from({ length: k }, (_, i) => v.getUint32(d + 7 + 4 * i, true));
    }
    o = d + z;
  }
  if (!r) m(30);

  const M = await DR({ wasmBinary: readFileSync(H + "draco/draco_decoder.wasm") });
  const D = new M.Decoder(), B = new M.DecoderBuffer(), S = new M.Mesh();
  B.Init(new Int8Array(r.buffer, r.byteOffset, r.byteLength), r.byteLength);
  const s = D.DecodeBufferToMesh(B, S);
  if (!s.ok() || S.ptr === 0) m(31);
  const np = S.num_points(), nf = S.num_faces();
  const g = (u, k, f) => {
    const a = D.GetAttributeByUniqueId(S, u);
    if (!a || a.ptr === 0) return null;
    const n = np * k, y = n * (f ? 4 : 1), p = M._malloc(y);
    D.GetAttributeDataArrayForAllPoints(S, a, f ? M.DT_FLOAT32 : M.DT_UINT8, y, p);
    const x = f ? new Float32Array(M.HEAPF32.buffer, p, n).slice() : new Uint8Array(M.HEAPU8.buffer, p, n).slice();
    M._free(p);
    return x;
  };
  const P = g(0, 3, true), N = g(1, 3, true), U = g(2, 2, true), T = g(3, 4, false), C = g(4, 4, false);
  if (!P) m(32);
  const ip = M._malloc(nf * 12);
  D.GetTrianglesUInt32Array(S, nf * 12, ip);
  const I = new Uint32Array(M.HEAPU32.buffer, ip, nf * 3).slice();
  M._free(ip);

  if (!L || L[0] !== 0 || L[L.length - 1] !== nf) { L = [0, nf]; t = 0; q = 0; }
  const h = Buffer.from("version 4.00\n");
  const O = Buffer.alloc(h.length + 24 + np * 40 + nf * 12 + L.length * 4);
  h.copy(O);
  let o = h.length;
  O.writeUInt16LE(24, o); O.writeUInt16LE(t, o + 2); O.writeUInt32LE(np, o + 4); O.writeUInt32LE(nf, o + 8);
  O.writeUInt16LE(L.length, o + 12); O.writeUInt16LE(0, o + 14); O.writeUInt32LE(0, o + 16);
  O.writeUInt16LE(0, o + 20); O[o + 22] = q; O[o + 23] = 0;
  o += 24;
  for (let i = 0; i < np; i++, o += 40) {
    for (let k = 0; k < 3; k++) O.writeFloatLE(P[i * 3 + k], o + 4 * k);
    for (let k = 0; k < 3; k++) O.writeFloatLE(N ? N[i * 3 + k] : 0, o + 12 + 4 * k);
    O.writeFloatLE(U ? U[i * 2] : 0, o + 24); O.writeFloatLE(U ? U[i * 2 + 1] : 0, o + 28);
    for (let k = 0; k < 4; k++) O[o + 32 + k] = T ? T[i * 4 + k] : (k === 3 ? 255 : 127);
    for (let k = 0; k < 4; k++) O[o + 36 + k] = C ? C[i * 4 + k] : 255;
  }
  for (let i = 0; i < I.length; i++, o += 4) O.writeUInt32LE(I[i], o);
  for (const l of L) { O.writeUInt32LE(l, o); o += 4; }
  return O;
}

const ch = [];
for await (const x of process.stdin) ch.push(x);
try { process.stdout.write(await c(Buffer.concat(ch))); }
catch (e) { process.stderr.write(`################# MALFUNCTION ${typeof e === "number" ? e : 33} #################\n`); process.exit(1); }
