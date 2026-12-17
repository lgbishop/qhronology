from qhronology.quantum.gates import Rotation, Hadamard, Not, Pauli
from qhronology.quantum.circuits import QuantumCircuit

# Circuit for GHZ state generation
HII = Hadamard(targets=[0], num_systems=3)
CNI = Not(targets=[1], controls=[0], num_systems=3)
ICN = Not(targets=[2], controls=[1], num_systems=3)

generator_ghz = QuantumCircuit(gates=[HII, CNI, ICN])
generator_ghz.diagram()

# Circuit for W state generation
RII = Rotation(
    axis=2,
    angle="2*acos(1/sqrt(3))",
    targets=[0],
    num_systems=3,
    label="R",
)
CHI = Hadamard(targets=[1], controls=[0], num_systems=3)
ICN = Not(targets=[2], controls=[1], num_systems=3)
CNI = Not(targets=[1], controls=[0], num_systems=3)
XII = Pauli(index=1, targets=[0], num_systems=3)

generator_w = QuantumCircuit(gates=[RII, CHI, ICN, CNI, XII])
generator_w.diagram()

# Tensor composition
generators = generator_ghz & generator_w
generators.diagram()

# Output
ghz_state = generators.state(traces=[3,4,5], notation="ρ_GHZ")
w_state = generators.state(traces=[0,1,2], notation="ρ_W")

# Results
ghz_state.print()
w_state.print()