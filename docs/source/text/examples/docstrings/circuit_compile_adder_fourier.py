from qhronology.quantum.states import VectorState
from qhronology.quantum.gates import Phase, Measurement, Fourier
from qhronology.quantum.circuits import QuantumCircuit
from qhronology.mechanics.matrices import encode, ket

import numpy as np
import sympy as sp

augend_integer = 5
addend_integer = 5
encoding_depth = 4

systems_sum = list(range(encoding_depth, 2 * encoding_depth))

# Input
augend_state = VectorState(
    spec=encode(integer=augend_integer, num_systems=encoding_depth),
    label="x",
)
addend_state = VectorState(
    spec=encode(integer=addend_integer, num_systems=encoding_depth),
    label="y",
)

# Gates
QFT = Fourier(targets=systems_sum, label=" QFT ")
IQFT = Fourier(targets=systems_sum, conjugation=True, label="QFT^†")

CPHASE = []
for i in range(0, encoding_depth):
    count = encoding_depth - i
    for j in range(0, count):
        CPHASE.append(
            Phase(
                targets=[i + encoding_depth],
                controls=[j + i],
                exponent=sp.Rational(1, (2**j)),
                num_systems=2 * encoding_depth,
                label=f"{2**j}",
                family="GATE",
            )
        )

METER = Measurement(
    operators=[ket(0), ket(1)],
    targets=systems_sum,
    label=" M ",
)

# Circuit
circuit = QuantumCircuit(
    inputs=[augend_state, addend_state],
    gates=[QFT] + CPHASE + [IQFT] + [METER],
    numerical=True,
    array=True,
    dtype=np.complex64,
)
circuit.diagram(sep=(0, 1))

# Compile
circuit.compile(dtype=float, headings=True, align=True)