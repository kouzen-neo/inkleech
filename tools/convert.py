"""Convert the TextSeg model (ONNX) to the MTC1 format read by the Blood engine.

Usage: python tools/convert.py small.onnx model/small.mtc

MTC1 (all little endian):
  "MTC1", u32 op_count, u32 slot_count, u32 output_slot, u32 f32_count
  f32[3] mean, f32[3] std
  op: 11 x u32 (kind, a, b, out, ic, oc, k, stride, activation, weight_offset, bias_offset)
  f32[f32_count] weights
Weight layout: plain conv [group16][ky][kx][ic][16 or 8], depthwise [ky][kx][c8].
"""
import struct, sys
import numpy as np, onnx
from onnx import numpy_helper

CONV, DW, GAP, MULC, ADD, CAT, UP2 = range(7)
ACT = {"Relu": 1, "HardSwish": 2, "HardSigmoid": 3, "Sigmoid": 4}
r8 = lambda n: (n + 7) // 8 * 8

g = onnx.load(sys.argv[1]).graph
W = {i.name: numpy_helper.to_array(i) for i in g.initializer}
nodes = list(g.node)
made_by = {o: n for n in nodes for o in n.output}
used_by = {}
for n in nodes:
    for i in n.input:
        used_by.setdefault(i, []).append(n)

ops, blob, nblob, alias, ch = [], [], 0, {}, {}

def store(a):
    global nblob
    a = np.ascontiguousarray(a, np.float32).ravel()
    blob.append(a); nblob += a.size
    return nblob - a.size

def attr(n, name, d=None):
    for a in n.attribute:
        if a.name == name:
            return onnx.helper.get_attribute_value(a)
    return d

nm = lambda t: alias.get(t, t)
INPUT = next(n for n in nodes if n.op_type == "Div").output[0]
ch[INPUT] = 3
for n in nodes:
    t, out = n.op_type, n.output[0]
    if t == "Conv":
        w, b = W[n.input[1]], W[n.input[2]]
        oc, ic, k, _ = w.shape
        group, s = attr(n, "group", 1), attr(n, "strides")[0]
        assert attr(n, "pads")[0] == k // 2 and attr(n, "dilations", [1])[0] == 1
        act = 0
        c = used_by.get(out, [])
        if len(c) == 1 and c[0].op_type in ACT:
            act = ACT[c[0].op_type]
            if act == 3:
                assert abs(attr(c[0], "alpha") - 1 / 6) < 1e-4 and attr(c[0], "beta", 0.5) == 0.5
            alias[c[0].output[0]] = out
        bias = np.zeros(r8(oc), np.float32); bias[:oc] = b
        if group == 1:
            p = np.zeros((r8(oc), ic, k, k), np.float32); p[:oc] = w
            q = [p[i:i + 16].transpose(2, 3, 1, 0).ravel() for i in range(0, r8(oc), 16)]
            wo, kind = store(np.concatenate(q)), CONV
        else:
            assert group == oc and oc % 8 == 0
            wo, kind, ic = store(w[:, 0].transpose(1, 2, 0)), DW, oc
        ops.append([kind, nm(n.input[0]), None, out, ic, oc, k, s, act, wo, store(bias)]); ch[out] = oc
    elif t in ACT:
        assert out in alias
    elif t == "ReduceMean":
        a = nm(n.input[0]); ch[out] = ch[a]; ops.append([GAP, a, None, out, ch[a], ch[a], 0, 0, 0, 0, 0])
    elif t in ("Mul", "Add"):
        a, b = nm(n.input[0]), nm(n.input[1]); ch[out] = ch[a]
        ops.append([MULC if t == "Mul" else ADD, a, b, out, ch[a], ch[a], 0, 0, 0, 0, 0])
    elif t == "Resize":
        a = nm(n.input[0]); ch[out] = ch[a]; ops.append([UP2, a, None, out, ch[a], ch[a], 0, 0, 0, 0, 0])
    elif t == "Concat" and nm(n.input[0]) in ch:
        a, b = map(nm, n.input); assert ch[a] % 8 == 0
        ch[out] = ch[a] + ch[b]; ops.append([CAT, a, b, out, ch[a], ch[b], 0, 0, 0, 0, 0])
    else:
        assert t in ("Constant", "Shape", "Slice", "Cast", "Gather", "Unsqueeze", "Concat", "Sub", "Div"), t

# Slots are reused after a tensor is last read, to keep memory small.
last = {}
for i, o in enumerate(ops):
    for x in (o[1], o[2]):
        if x: last[x] = i
OUTPUT = nm(g.output[0].name)
slot, free, n = {INPUT: 0}, [], 1
for i, o in enumerate(ops):
    a, b, out = o[1:4]
    if free: slot[out] = free.pop()
    else: slot[out] = n; n += 1
    o[1], o[2], o[3] = slot[a], slot[b] if b else 0, slot[out]
    for x in {a, b} - {None}:
        if last[x] == i: free.append(slot[x])
d = np.concatenate(blob)
with open(sys.argv[2], "wb") as f:
    f.write(b"MTC1" + struct.pack("<4I", len(ops), n, slot[OUTPUT], d.size))
    f.write(W["mean"].astype("<f4").tobytes() + W["std"].astype("<f4").tobytes())
    for o in ops: f.write(struct.pack("<11I", *o))
    f.write(d.astype("<f4").tobytes())
print(len(ops), "ops,", n, "slots,", d.size, "weights, mean/std", W["mean"].ravel(), W["std"].ravel())
