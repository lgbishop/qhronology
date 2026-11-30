from qhronology.quantum.gates import *

U = Unitary(angles=("θ", "φ", "λ"))
U.diagram()
print(repr(U.output()))
U.print()