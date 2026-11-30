from qhronology.quantum.gates import *

I = Unitary(angles=(0, 0, 0), label="I")
I.diagram()
print(repr(I.output()))
I.print()