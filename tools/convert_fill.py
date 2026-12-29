"""Convert Hayai Inpaint Nano (ONNX) to the MTC1 format (see mtc.py).

Usage: python tools/convert_fill.py hayai_inpaint_nano_512.onnx model/hayai.mtc
The model: https://huggingface.co/JustANormalTinkerer/hayai-inpaint-nano (Apache-2.0)

Only the part from the first to the last convolution is converted. engine/fill.blood does the
color and wavelet steps around it.
"""
import os, sys, tempfile
import numpy as np, onnx, onnxruntime as ort
from onnx import numpy_helper
from mtc import *

# ONNX Runtime computes everything that depends on the fixed 512 x 512 size.
g = onnx.load(sys.argv[1])
for i in list(g.graph.input) + list(g.graph.output):
    i.type.tensor_type.shape.dim[0].Clear(); i.type.tensor_type.shape.dim[0].dim_value = 1
with tempfile.TemporaryDirectory() as d:
    o = ort.SessionOptions()
    o.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_BASIC
    o.optimized_model_filepath = os.path.join(d, "o.onnx")
    ort.InferenceSession(g.SerializeToString(), o, providers=["CPUExecutionProvider"])
    g = onnx.load(o.optimized_model_filepath).graph

W = {i.name: numpy_helper.to_array(i) for i in g.initializer}
nodes = list(g.node)
at = [i for i, n in enumerate(nodes) if n.op_type == "Conv"]
INPUT, OUTPUT = nodes[at[0]].input[0], nodes[at[-1]].output[0]
HOLE = next(n for n in nodes if n.op_type == "ReduceMean").output[0]

m = Model()
made = {}                      # tensor -> its op, to add an activation later
pos = {INPUT: range(18)}       # tensor -> where each channel is in memory
alias, lazy, stored = {}, {}, {}
nm = lambda t: alias.get(t, t)

def attr(n, name, d=None):
    for a in n.attribute:
        if a.name == name: return onnx.helper.get_attribute_value(a)
    return d

def keep(a):
    """Stores `a` once, however often it is used."""
    k = a.astype(np.float32).tobytes()
    if k not in stored: stored[k] = m.store(a)
    return stored[k]

def add(kind, a, b, out, oc, where=None, **more):
    made[out] = m.op(kind, a, b, out, len(pos[a]) if a else 0, oc, **more)
    pos[out] = where or range(oc)

def real(t):
    """The name of a tensor that is in memory; slices are only made when needed."""
    t = nm(t)
    if t in W:
        a = W[t]; assert a.ndim == 4 and a.shape[2] == a.shape[3]
        p = np.zeros((a.shape[2], a.shape[3], r8(a.shape[1])), np.float32); p[:, :, :a.shape[1]] = a[0].transpose(1, 2, 0)
        name = "const " + t
        if name not in made: add(CONST, None, None, name, a.shape[1], k=a.shape[2], weights=keep(p))
        return name
    if t in lazy and lazy[t][0] == "slice":
        _, a, lo, hi = lazy[t]
        name = "slice " + t
        if name not in made: assert lo % 8 == 0; add(SLICE, a, None, name, hi - lo, stride=lo)
        return name
    if t == HOLE and t not in made:
        w = np.zeros((1, 18, 1, 1), np.float32); w[0, 12:16] = 0.25
        add(CONV, INPUT, 0, t, 1, k=1, stride=1, weights=m.conv_weights(w), bias=keep(np.zeros(8, np.float32)))
    assert t in pos, (t, lazy.get(t))
    return t

def set_act(t, act):
    assert made[t][8] == 0 and made[t][0] in (CONV, DILATED, ADD), t
    made[t][8] = act

for n in nodes[at[0]:at[-1] + 1]:
    t, out, a = n.op_type, n.output[0], nm(n.input[0])
    if t == "Conv":
        w = W[n.input[1]]
        oc, ic, k, _ = w.shape
        s, d = attr(n, "strides")[0], attr(n, "dilations", [1])[0]
        assert attr(n, "pads")[0] == k // 2 * d
        bias = np.zeros(r8(oc), np.float32)
        if len(n.input) > 2: bias[:oc] = W[n.input[2]]
        lo = 0
        if a in lazy: _, a, lo, _ = lazy[a]
        else: a = real(a)
        if attr(n, "group", 1) == 1:
            where = [pos[a][lo + i] for i in range(ic)]
            wide = np.zeros((oc, where[-1] - where[0] + 1, k, k), np.float32)
            wide[:, [p - where[0] for p in where]] = w
            assert s == 1 and (d == 1 or k == 3)
            add(DILATED if d > 1 else CONV, a, where[0], out, oc, k=k, stride=d, weights=m.conv_weights(wide), bias=keep(bias))
            made[out][4] = wide.shape[1]
        else:
            assert attr(n, "group") == oc and oc % 8 == 0 and d == 1 and lo == 0 and list(pos[a]) == list(range(oc))
            add(DW, a, None, out, oc, k=k, stride=s, weights=m.store(w[:, 0].transpose(1, 2, 0)), bias=keep(bias))
    elif t == "Slice":
        lo, hi, axis = (int(W[i][0]) for i in n.input[1:4]); assert axis == 1
        lazy[out] = ("slice", a, lo, min(hi, len(pos[a])))
    elif t == "Sigmoid":
        lazy[out] = ("sigmoid", a)
    elif t == "Mul":
        b = nm(n.input[1])
        if b not in lazy or lazy[b][0] != "sigmoid": a, b = b, a
        gate = lazy[b][1]; assert lazy[b][0] == "sigmoid"
        if gate == a and a in lazy: lazy[out] = ("silu",) + lazy[a][1:]
        elif gate == a: set_act(a, SILU); alias[out] = a
        elif a in lazy and lazy[a][0] == "silu":
            _, x, lo, hi = lazy[a]; assert lazy[gate] == ("slice", x, hi, 2 * hi) and lo == 0 and hi % 8 == 0
            add(GLU, x, None, out, hi)
        else: set_act(gate, SIGMOID); add(MUL, real(a), gate, out, len(pos[a]))
    elif t == "Add":
        a, b = real(a), real(n.input[1]); add(ADD, a, b, out, len(pos[a]), pos[a])
        assert list(pos[a]) == list(pos[b])
    elif t == "Concat":
        x = real(a)
        for i, y in enumerate(map(real, n.input[1:])):
            r = out if i == len(n.input) - 2 else f"{out} {i}"
            shift = r8(max(pos[x]) + 1)
            add(CAT, x, y, r, max(pos[y]) + 1, list(pos[x]) + [shift + p for p in pos[y]]); made[r][4] = shift
            x = r
    elif t == "MatMul":
        # out = L x in x R over height and width: always a pair.
        if n.input[1] in W: lazy[out] = ("right", a, W[n.input[1]])
        else:
            _, x, r = lazy[nm(n.input[1])]; l = W[n.input[0]]
            add(MIX, x, None, out, len(pos[x]), k=l.shape[0], weights=keep(r.T), bias=keep(l))
    elif t == "Resize":
        assert attr(n, "mode") == b"linear" and attr(n, "coordinate_transformation_mode") == b"half_pixel"
        a = real(a); add(SMOOTH2, a, None, out, len(pos[a]))
    elif t == "AveragePool":
        assert attr(n, "kernel_shape") == [2, 2] and attr(n, "strides") == [2, 2] and not any(attr(n, "pads", [0]))
        a = real(a); add(HALF, a, None, out, len(pos[a]))
    else:
        raise SystemExit("unknown operation " + t)

m.write(sys.argv[2], INPUT, OUTPUT, [0, 0, 0], [1, 1, 1])
