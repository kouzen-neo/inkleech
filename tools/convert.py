"""Convert the TextSeg model (ONNX) to the MTC1 format (see mtc.py).

Usage: python tools/convert.py small.onnx model/small.mtc
"""
import sys
import numpy as np, onnx
from onnx import numpy_helper
from mtc import *

ACT = {"Relu": 1, "HardSwish": 2, "HardSigmoid": 3, "Sigmoid": 4}

g = onnx.load(sys.argv[1]).graph
W = {i.name: numpy_helper.to_array(i) for i in g.initializer}
nodes = list(g.node)
used_by = {}
for n in nodes:
    for i in n.input:
        used_by.setdefault(i, []).append(n)

m, alias, ch = Model(), {}, {}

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
            wo, kind = m.conv_weights(w), CONV
        else:
            assert group == oc and oc % 8 == 0
            wo, kind, ic = m.store(w[:, 0].transpose(1, 2, 0)), DW, oc
        m.op(kind, nm(n.input[0]), 0, out, ic, oc, k, s, act, wo, m.store(bias)); ch[out] = oc
    elif t in ACT:
        assert out in alias
    elif t == "ReduceMean":
        a = nm(n.input[0]); ch[out] = ch[a]; m.op(GAP, a, None, out, ch[a], ch[a])
    elif t in ("Mul", "Add"):
        a, b = nm(n.input[0]), nm(n.input[1]); ch[out] = ch[a]
        m.op(MULC if t == "Mul" else ADD, a, b, out, ch[a], ch[a])
    elif t == "Resize":
        a = nm(n.input[0]); ch[out] = ch[a]; m.op(UP2, a, None, out, ch[a], ch[a])
    elif t == "Concat" and nm(n.input[0]) in ch:
        a, b = map(nm, n.input); assert ch[a] % 8 == 0
        ch[out] = ch[a] + ch[b]; m.op(CAT, a, b, out, ch[a], ch[b])
    else:
        assert t in ("Constant", "Shape", "Slice", "Cast", "Gather", "Unsqueeze", "Concat", "Sub", "Div"), t

m.write(sys.argv[2], INPUT, nm(g.output[0].name), W["mean"], W["std"])
