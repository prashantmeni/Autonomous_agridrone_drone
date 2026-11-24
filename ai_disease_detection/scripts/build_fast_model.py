"""Build a faster, numerically-identical ONNX variant of a 4-bit weight-only model.

Why this exists
---------------
AgriSmart's India model (DINOv2 ViT-B/14, 387 classes) ships with its weights
quantised to 4 bits and stored as ONNX `MatMulNBits` nodes. That is a good
trade on a laptop: the file is small and onnxruntime's x86 kernel is fast.

On a Raspberry Pi (ARM64) it is a bad one. onnxruntime has no optimised ARM64
path for `MatMulNBits`, and for the transformer's fc2 shape (K=3072, N=768) it
is pathologically slow: 179 ms per node against 41 ms for the very same GEMM
with plain fp32 weights. Measured on a Pi 4, that one shape is 64% of the
model's entire runtime.

`MatMulNBits` computes `A @ dequant(W).T`, where `dequant(W)` is the exact fp32
matrix the kernel reconstructs from the 4-bit payload. Replacing the op with a
standard fp32 `MatMul` over that same matrix therefore changes nothing about
the numbers - only about which kernel runs them. Measured on a Pi 4:

    original (all 4-bit)      3574 ms
    fc2 dequantised to fp32   1844 ms     1.94x faster, same predictions
    everything in fp32        1576 ms     2.27x faster, but 326 MB of weights

The dequantised matrix is obtained from onnxruntime itself: feeding an
identity matrix as A makes `MatMulNBits` return exactly `dequant(W).T`. That
avoids reimplementing (and getting wrong) the 4-bit nibble packing.

Usage
-----
    python build_fast_model.py --src models/india_v1.onnx \
                               --dst models/india_v1_fast.onnx \
                               --convert fc2

`--convert fc2` only rewrites the slow shape and keeps the model at ~153 MB,
which is what the Pi wants (it has 905 MB of RAM in total). `--convert all`
rewrites every `MatMulNBits` node for the fastest possible result, at ~326 MB.

The generated model stores its weights in ONNX external-data format, so the
output is two files: `<dst>` and `<dst>.data`. Keep them together.

Requires `onnx` and `onnxruntime`; both are available for CPython 3.11-3.13 on
aarch64.
"""
from __future__ import annotations

import argparse
import gc
import os
import sys
import time

import numpy as np
import onnx
import onnxruntime as ort
from onnx import TensorProto, helper, numpy_helper

# The shape whose 4-bit kernel is pathological on ARM64: the transformer's
# second MLP layer, K=3072 -> N=768.
SLOW_SHAPE = {"K": 3072, "N": 768}


def _value_info(name, shape, elem_type=TensorProto.FLOAT):
    return helper.make_tensor_value_info(name, elem_type, shape)


def _node_attrs(node):
    return {a.name: onnx.helper.get_attribute_value(a) for a in node.attribute}


def dequantize_matmul_nbits(b_q, scales, K, N, bits, block_size):
    """Return the exact fp32 weight matrix (shape [K, N]) MatMulNBits uses.

    The identity trick: MatMulNBits(I) == I @ dequant(W).T == dequant(W).T.
    """
    graph = helper.make_graph(
        [helper.make_node(
            "MatMulNBits", ["I", "B", "S"], ["out"],
            domain="com.microsoft", name="deq",
            K=K, N=N, bits=bits, block_size=block_size)],
        "g",
        [_value_info("I", [K, K])],
        [_value_info("out", [K, N])],
        [numpy_helper.from_array(b_q, "B"), numpy_helper.from_array(scales, "S")],
    )
    model = helper.make_model(
        graph,
        opset_imports=[helper.make_opsetid("", 17),
                       helper.make_opsetid("com.microsoft", 1)],
    )
    model.ir_version = 8

    opts = ort.SessionOptions()
    opts.log_severity_level = 3
    opts.enable_cpu_mem_arena = False
    session = ort.InferenceSession(model.SerializeToString(), opts,
                                   providers=["CPUExecutionProvider"])
    out = session.run(None, {"I": np.eye(K, dtype=np.float32)})[0]
    del session
    gc.collect()
    return np.ascontiguousarray(out.astype(np.float32))


def build(src: str, dst: str, convert: str = "fc2") -> None:
    t0 = time.time()
    print(f"loading {src} ...", flush=True)
    model = onnx.load(src)
    graph = model.graph
    initializers = {t.name: t for t in graph.initializer}

    targets = [n for n in graph.node if n.op_type == "MatMulNBits"]
    print(f"MatMulNBits nodes: {len(targets)}", flush=True)
    if not targets:
        raise SystemExit(f"{src} contains no MatMulNBits nodes; nothing to do")

    if convert == "fc2":
        selected = [n for n in targets
                    if _node_attrs(n).get("K") == SLOW_SHAPE["K"]
                    and _node_attrs(n).get("N") == SLOW_SHAPE["N"]]
        print(f"converting the slow fc2-shaped nodes only: {len(selected)}", flush=True)
    else:
        selected = targets

    new_nodes = []
    new_initializers = []
    removed = set()
    total = 0

    for idx, node in enumerate(selected, 1):
        attrs = _node_attrs(node)
        K, N = attrs["K"], attrs["N"]
        bits, block_size = attrs["bits"], attrs["block_size"]
        b_name, s_name = node.input[1], node.input[2]

        weight = dequantize_matmul_nbits(
            numpy_helper.to_array(initializers[b_name]),
            numpy_helper.to_array(initializers[s_name]),
            K, N, bits, block_size,
        )
        if weight.shape != (K, N):
            raise SystemExit(f"unexpected dequantized shape {weight.shape} != {(K, N)}")

        weight_name = f"{node.name or f'mm{idx}'}_fp32"
        new_initializers.append(numpy_helper.from_array(weight, weight_name))
        new_nodes.append(helper.make_node(
            "MatMul", [node.input[0], weight_name], list(node.output),
            name=f"{node.name}_matmul",
        ))
        removed.update({b_name, s_name})
        total += weight.nbytes
        del weight
        gc.collect()
        print(f"  [{idx}/{len(selected)}] {node.name}: K={K} N={N} -> fp32 "
              f"({total / 1e6:.1f} MB so far)", flush=True)

    # Swap the MatMulNBits nodes for their fp32 replacements, matched by the
    # output tensor they produce.
    replacement = {n.output[0]: n for n in new_nodes}
    rebuilt = [replacement.get(n.output[0], n) if n.op_type == "MatMulNBits" else n
               for n in graph.node]
    del graph.node[:]
    graph.node.extend(rebuilt)

    # Attach the fp32 weights and drop the quantized ones they replace.
    kept = [t for t in graph.initializer if t.name not in removed]
    del graph.initializer[:]
    graph.initializer.extend(kept)
    graph.initializer.extend(new_initializers)
    del initializers, new_initializers
    gc.collect()

    data_file = dst + ".data"
    onnx.save_model(
        model, dst,
        save_as_external_data=True,
        all_tensors_to_one_file=True,
        location=os.path.basename(data_file),
        size_threshold=1024,
    )
    size = os.path.getsize(dst) + (os.path.getsize(data_file)
                                   if os.path.exists(data_file) else 0)
    print(f"\nwrote {dst} (+ {os.path.basename(data_file)})  total {size / 1e6:.1f} MB "
          f"in {time.time() - t0:.0f} s", flush=True)


def verify(src: str, dst: str) -> None:
    """Check the rebuilt model against the original on a random input."""
    print("\nvalidating: original vs converted must agree", flush=True)
    opts = ort.SessionOptions()
    opts.log_severity_level = 3
    opts.enable_cpu_mem_arena = False

    x = np.random.randn(1, 3, 224, 224).astype(np.float32)
    original = ort.InferenceSession(src, opts, providers=["CPUExecutionProvider"])
    o1 = original.run(None, {original.get_inputs()[0].name: x})[0]
    del original
    gc.collect()

    converted = ort.InferenceSession(dst, opts, providers=["CPUExecutionProvider"])
    o2 = converted.run(None, {converted.get_inputs()[0].name: x})[0]

    diff = float(np.abs(o1 - o2).max())
    print(f"  max |orig - converted| = {diff:.3e}")
    print(f"  argmax orig={int(o1.argmax())} converted={int(o2.argmax())} "
          f"match={int(o1.argmax()) == int(o2.argmax())}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", required=True, help="original .onnx model")
    parser.add_argument("--dst", required=True, help="output .onnx model")
    parser.add_argument("--convert", choices=["fc2", "all"], default="fc2",
                        help="fc2: only the slow shape (small, Pi-friendly); "
                             "all: every MatMulNBits node (fastest, 326 MB)")
    parser.add_argument("--no-verify", action="store_true",
                        help="skip the comparison against the original")
    args = parser.parse_args()

    build(args.src, args.dst, args.convert)
    if not args.no_verify:
        verify(args.src, args.dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
