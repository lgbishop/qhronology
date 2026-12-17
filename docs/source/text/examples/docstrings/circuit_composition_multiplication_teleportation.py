from qhronology.quantum.states import VectorState
from qhronology.quantum.gates import Hadamard, Not, Measurement, Pauli
from qhronology.quantum.circuits import QuantumCircuit
from qhronology.mechanics.matrices import ket

# Circuit for input states
teleporting_state = VectorState(
    spec=[["a", "b"]],
    symbols={"a": {"complex": True}, "b": {"complex": True}},
    substitutions=[("a*conjugate(a) + b*conjugate(b)", 1)],
    label="ψ",
)
zero_state = VectorState(spec=[(1, [0])], label="0")
bell_state = VectorState(
    spec=[(1, [0, 0]), (1, [1, 1])],
    norm=1,
    label="Φ+",
)

input_states = QuantumCircuit(
    inputs=[teleporting_state, zero_state, zero_state, bell_state]
)
input_states.diagram(sep=(5, 1))

# Circuit for Bell state preparation
IHI = Hadamard(targets=[1])
ICN = Not(targets=[2], controls=[1])

bell_preparation = QuantumCircuit(gates=[IHI, ICN])
bell_preparation.diagram(sep=(2, 1), force_separation=True, visible={"gates"})

# Circuit for entanglement generation
CNI = Not(targets=[1], controls=[0])
HII = Hadamard(targets=[0])

entanglement = QuantumCircuit(gates=[CNI, HII])
entanglement.diagram(sep=(2, 1), force_separation=True, visible={"gates"})

# Circuit for measurements
IMI = Measurement(
    operators=[ket(0), ket(1)],
    observable=False,
    targets=[1],
)
MII = Measurement(
    operators=[ket(0), ket(1)],
    observable=False,
    targets=[0],
)
ICX = Pauli(index=1, targets=[2], controls=[1])
CIZ = Pauli(index=3, targets=[2], controls=[0])

measurements = QuantumCircuit(
    gates=[IMI, MII, ICX, CIZ],
    traces=[0, 1],
)
measurements.diagram(sep=(2, 1), force_separation=True, visible={"gates", "outputs"})

# Multiplication composition
teleporter_postselected = (
    input_states * bell_preparation * entanglement * measurements
)
teleporter_postselected.postselections += [(bell_state, [2, 3])]
teleporter_postselected.diagram(sep=(2, 1), force_separation=True)

# Output
teleported_state = teleporter_postselected.state(norm=1, label="ρ")

# Results
teleporting_state.print()
teleported_state.print()
