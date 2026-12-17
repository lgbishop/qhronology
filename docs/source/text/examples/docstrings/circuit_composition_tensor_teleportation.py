from qhronology.quantum.states import VectorState
from qhronology.quantum.gates import Hadamard, Not, Measurement, Pauli
from qhronology.quantum.circuits import QuantumCircuit
from qhronology.mechanics.matrices import ket

# Circuit for teleportation
teleporting_state = VectorState(
    spec=[["a", "b"]],
    symbols={"a": {"complex": True}, "b": {"complex": True}},
    substitutions=[("a*conjugate(a) + b*conjugate(b)", 1)],
    label="ψ",
)

IHI = Hadamard(targets=[1], num_systems=3)
ICN = Not(targets=[2], controls=[1], num_systems=3)
CNI = Not(targets=[1], controls=[0], num_systems=3)
HII = Hadamard(targets=[0], num_systems=3)
IMI = Measurement(
    operators=[ket(0), ket(1)],
    observable=False,
    targets=[1],
    num_systems=3,
)
MII = Measurement(
    operators=[ket(0), ket(1)],
    observable=False,
    targets=[0],
    num_systems=3,
)
ICX = Pauli(index=1, targets=[2], controls=[1], num_systems=3)
CIZ = Pauli(index=3, targets=[2], controls=[0], num_systems=3)

teleporter = QuantumCircuit(
    inputs=[teleporting_state],
    gates=[IHI, ICN, CNI, HII, IMI, MII, ICX, CIZ],
    traces=[0, 1],
)
teleporter.diagram(sep=(2, 1), force_separation=True)

# Circuit for Bell state preselection
bell_state = VectorState(
    spec=[(1, [0, 0]), (1, [1, 1])],
    norm=1,
    label="Φ+",
)

bell_preselection = QuantumCircuit(inputs=[bell_state])
bell_preselection.diagram()

# Tensor composition
teleporter_postselected = teleporter & bell_preselection
teleporter_postselected.postselections += [(bell_state, [2, 3])]
teleporter_postselected.diagram(sep=(2, 1), force_separation=True)

# Output
teleported_state = teleporter_postselected.state(norm=1, label="ρ")

# Results
teleporting_state.print()
teleported_state.print()