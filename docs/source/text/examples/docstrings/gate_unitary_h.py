from qhronology.quantum.gates import *

H = Unitary(
    angles=(sp.pi / 2, 0, sp.pi),
    coefficient=sp.exp(-sp.pi * sp.I / 4).rewrite(sp.sqrt),
    label="H",
)
H.diagram()
print(repr(H.output(simplification=True)))
H.print(simplification=True)