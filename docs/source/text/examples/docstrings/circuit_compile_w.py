from qhronology.quantum.gates import Rotation, Hadamard, Not
from qhronology.quantum.circuits import QuantumCircuit

import sympy as sp
import numpy as np

# Gates
RII = Rotation(
    axis=2,
    angle=2 * sp.acos(1 / sp.sqrt(3)),
    targets=[0],
    label="R",
)
CHI = Hadamard(targets=[1], controls=[0])
ICN = Not(targets=[2], controls=[1])
CNI = Not(targets=[1], controls=[0])
NII = Not(targets=[0])

# Circuit
circuit = QuantumCircuit(
    gates=[RII, CHI, ICN, CNI, NII],
)
circuit.diagram()

# Compile
circuit.compile(dtype=np.float32, headings=True)