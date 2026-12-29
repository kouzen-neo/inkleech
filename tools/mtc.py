"""The MTC1 model format read by engine/network.blood.

MTC1 (all little endian):
  "MTC1", u32 op_count, u32 slot_count, u32 output_slot, u32 f32_count
  f32[3] mean, f32[3] std
  op: 11 x u32 (kind, a, b, out, ic, oc, k, stride, activation, weight_offset, bias_offset)
  f32[f32_count] weights
Slot 0 is the input. Weight layout: plain conv [group16][ky][kx][ic][16 or 8], depthwise [ky][kx][c8].
For a plain conv `b` is the first input channel; for a dilated one `stride` is the dilation.
"""
import struct
import numpy as np

CONV, DW, GAP, MULC, ADD, CAT, UP2, DILATED, GLU, MUL, MIX, CONST, SMOOTH2, SLICE, HALF = range(15)
CONVS = (CONV, DILATED)
SIGMOID, SILU = 5, 6
r8 = lambda n: (n + 7) // 8 * 8


class Model:
    def __init__(self):
        self.ops, self.blob, self.size = [], [], 0

    def store(self, a):
        a = np.ascontiguousarray(a, np.float32).ravel()
        self.blob.append(a)
        self.size += a.size
        return self.size - a.size

    def op(self, kind, a, b, out, ic, oc, k=0, stride=0, act=0, weights=0, bias=0):
        self.ops.append([kind, a, b, out, ic, oc, k, stride, act, weights, bias])
        return self.ops[-1]

    def conv_weights(self, w):
        """Stores plain conv weights [oc, ic, k, k]."""
        oc, ic, k, _ = w.shape
        p = np.zeros((r8(oc), ic, k, k), np.float32)
        p[:oc] = w
        return self.store(np.concatenate([p[i:i + 16].transpose(2, 3, 1, 0).ravel() for i in range(0, r8(oc), 16)]))

    def write(self, path, first, output, mean, std):
        """Tensors `a`, `b` and `out` are names until here. Slots are reused after a tensor is last read."""
        reads = lambda o: [x for x in (o[1], None if o[0] in CONVS else o[2]) if x]
        last = {x: i for i, o in enumerate(self.ops) for x in reads(o)}
        slot, free, n = {first: 0}, [], 1
        for i, o in enumerate(self.ops):
            used, out = set(reads(o)), o[3]
            if free: slot[out] = free.pop()
            else: slot[out] = n; n += 1
            o[1] = slot[o[1]] if o[1] else 0
            if o[0] not in CONVS: o[2] = slot[o[2]] if o[2] else 0
            o[3] = slot[out]
            for x in sorted(used):
                if last[x] == i: free.append(slot[x])
        d = np.concatenate(self.blob)
        d = np.concatenate([d, np.zeros(r8(d.size) - d.size, np.float32)])
        with open(path, "wb") as f:
            f.write(b"MTC1" + struct.pack("<4I", len(self.ops), n, slot[output], d.size))
            f.write(np.asarray(mean, "<f4").tobytes() + np.asarray(std, "<f4").tobytes())
            for o in self.ops: f.write(struct.pack("<11I", *o))
            f.write(d.astype("<f4").tobytes())
        print(len(self.ops), "ops,", n, "slots,", d.size, "weights")
