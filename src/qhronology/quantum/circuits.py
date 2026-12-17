# Project: Qhronology (https://github.com/lgbishop/qhronology)
# Author: lgbishop <lgbishop@qhronology.org>
# Copyright: Lachlan G. Bishop 2025
# License: AGPLv3 (non-commercial use), proprietary (commercial use)
# For more details, see the README in the project repository:
# https://github.com/lgbishop/qhronology,
# or visit the website:
# https://qhronology.org.

"""
A class for the creation of quantum circuits.
"""

# https://peps.python.org/pep-0649/
# https://peps.python.org/pep-0749/
from __future__ import annotations
import copy
from itertools import zip_longest
from typing import Any

import numpy as np

from qhronology.mechanics.matrices import decode, encode
from qhronology.mechanics.operations import densify
from qhronology.quantum.gates import (
    GateInterleave,
    GateStack,
    Measurement,
    Not,
    QuantumGate,
    _Single,
)
from qhronology.quantum.states import QuantumState
from qhronology.utilities.classification import (
    Forms,
    Kinds,
    Shapes,
    arr,
    expr,
    mat,
    matrix_form,
    matrix_shape,
    num,
    sym,
)
from qhronology.utilities.diagrams import (
    DiagramCircuit,
    DiagramColumn,
    Families,
    Sections,
    Styles,
)
from qhronology.utilities.helpers import (
    adjust_targets,
    apply_substitutions,
    cast,
    check_systems_conflicts,
    conjugate_transpose,
    count_systems,
    extract_representation,
    extract_representation,
    flatten_list,
    generate_identity,
    generate_zeros,
    matrix_multiplication,
    recursively_simplify,
    symbolize_expression,
    symbolize_substitutions,
    tensor_product,
)
from qhronology.utilities.objects import QuantumObject
from qhronology.utilities.symbolics import SymbolicsProperties


class QuantumCircuit(SymbolicsProperties):
    """A class for creating quantum circuits and storing their metadata.

    Instances provide complete descriptions of quantum circuits, along with various associated attributes (such as mathematical conditions, including normalization).
    The circuit's input is recorded as a list of :py:class:`~qhronology.quantum.states.QuantumState` objects, with the composition of the elements of this forming the total input.
    Similarly, the circuit's transformation on its input is recorded as a list of :py:class:`~qhronology.quantum.gates.QuantumGate` objects, with the product of the (linear) elements of this list forming the total transformation (e.g., unitary matrix).

    Arguments
    ---------
    inputs : list[QuantumState]
        An ordered list of :py:class:`~qhronology.quantum.states.QuantumState` instances.
        The total input state is the tensor product of these individual states in the order in which they appear in :python:`inputs`.
        Must all have the same dimensionality.
        Defaults to :python:`[]`.
    gates : list[QuantumGate]
        An ordered list of :py:class:`~qhronology.quantum.gates.QuantumGate` instances.
        The total gate is the product of these individual gates in the order in which they appear in :python:`gates`.
        Must all have the same dimensionality and number of systems.
        Defaults to :python:`[]`.
    traces : list[int]
        The numerical indices of the subsystems to be traced over.
        Defaults to :python:`[]`.
    postselections : list[tuple[mat | arr | QuantumObject, list[int]]]
        A list of 2-tuples of vectors or matrix operators paired with indices of their postselection target systems.
        Must all have the same dimensionality.
        Defaults to :python:`[]`.
    numerical : bool
        Whether to cast the elements of the circuit's output matrices as floating-point values (:python:`True`) (if possible) or exact values (:python:`False`).
        Defaults to :python:`False`.
    array : bool
        Whether to cast the circuit's output matrices as NumPy arrays (:python:`True`) or SymPy matrices (:python:`False`).
        Defaults to :python:`False`.
    dtype : type[num]
        The data type to which the values in the array representations of the circuit's output matrices are cast.
        Only applies when :python:`numerical` and :python:`array` are both :python:`True`.
        Defaults to :python:`numpy.complex128`.
    symbols : dict[sym | str, dict[str, Any]]
        A dictionary in which the keys are individual symbols and the values are dictionaries of their respective SymPy keyword-argument :python:`assumptions`.
        The value of the :python:`symbols` property of all states in :python:`inputs` and gates in :python:`gates` are automatically merged into the instance's corresponding :python:`symbols` property.
        Defaults to :python:`{}`.
    substitutions : list[tuple[num | expr | str, num | expr | str]]
        A list of 2-tuples of substitutions to be applied to all objects (such as states and gates) computed from the circuit.
        All instances of the expression in each tuple's first element are replaced by the expression in the respective second element.
        This uses the same format as the SymPy :python:`subs()` method.
        The value of the :python:`substitutions` property of all states in :python:`inputs` and gates in :python:`gates` are automatically merged into the instance's corresponding :python:`substitutions` property.
        Defaults to :python:`[]`.
    simplification : bool
        Whether to perform mathematical simplification on all objects (i.e., states and gates) computed from the circuit.
        If :python:`False`, does not simplify.
        Defaults to :python:`False`.


    .. raw:: latex

       \\enlargethispage{2\\baselineskip}

    Note
    ----
    All states, gates, and postselections recorded in the instance must share the same dimensionality (i.e., the value of the :python:`dim` property).

    Note
    ----
    For convenience, each gate in a circuit automatically expands (with empty wires) to match either the one with the most systems or the number of systems spanned by the input states, whichever is largest.

    .. raw:: latex

        \\enlargethispage{-\\baselineskip}

    Note
    ----
    If the circuit's gates span more systems than the input states, then zero states (matching the dimensionality of the gates or other states) are automatically appended to the list of inputs.
    """

    def __init__(
        self,
        inputs: list[QuantumState] | None = None,
        gates: list[QuantumGate] | None = None,
        traces: list[int] | None = None,
        postselections: (
            list[tuple[mat | arr | QuantumObject, list[int]]] | None
        ) = None,
        numerical: bool | None = None,
        array: bool | None = None,
        dtype: type[num] | None = None,
        symbols: dict[sym | str, dict[str, Any]] | None = None,
        substitutions: list[tuple[num | expr | str, num | expr | str]] | None = None,
        simplification: bool | None = None,
    ):
        SymbolicsProperties.__init__(
            self,
            symbols=symbols,
            substitutions=substitutions,
            simplification=simplification,
        )
        inputs = [] if inputs is None else inputs
        gates = [] if gates is None else gates
        postselections = [] if postselections is None else postselections
        traces = [] if traces is None else traces
        numerical = False if numerical is None else numerical
        array = False if array is None else array
        dtype = np.complex128 if dtype is None else dtype

        self.inputs = inputs
        self.gates = gates
        self._postselections = postselections
        self._traces = traces
        self.postselections = postselections
        self.traces = traces
        self.numerical = numerical
        self.array = array
        self.dtype = dtype

    def __repr__(self) -> str:
        return repr(self.output())

    @property
    def inputs(self) -> list[QuantumState]:
        """An ordered list of :py:class:`~qhronology.quantum.states.QuantumState` instances.

        The total input state is the tensor product of these individual states in the order in which they appear in the list.

        Each state's :python:`symbols` and :python:`substitutions` properties are merged into their counterparts in the instance upon their addition to the :python:`inputs` property.
        """
        return self._inputs

    @inputs.setter
    def inputs(self, inputs: list[QuantumState]):
        inputs = flatten_list([copy.deepcopy(inputs)])
        for state in inputs:
            self.substitutions += list(state.substitutions)
            self.symbols |= dict(state.symbols)
        self._inputs = inputs

    @property
    def gates(self) -> list[QuantumGate]:
        """An ordered list of :py:class:`~qhronology.quantum.gates.QuantumGate` instances.

        The total gate is the product of these individual gates in the order in which they appear in the list.

        Must all have the same number of systems.

        Each gate's :python:`symbols` and :python:`substitutions` properties are merged into their counterparts in the instance upon their addition to the :python:`gates` property.
        """
        return self._gates

    @gates.setter
    def gates(self, gates: list[QuantumGate]):
        gates = flatten_list([copy.deepcopy(gates)])
        for gate in gates:
            self.substitutions += list(gate.substitutions)
            self.symbols |= dict(gate.symbols)
        self._gates = gates

    @property
    def postselections(self) -> list[tuple[mat | arr | QuantumObject, list[int]]]:
        """A list of 2-tuples of vectors or matrix operators paired with the indices of their postselection target systems.

        Any :python:`symbols` and :python:`substitutions` properties of each postselection are merged into their counterparts in the instance upon their addition to the :python:`postselections` property.
        """
        return self._postselections

    @postselections.setter
    def postselections(
        self, postselections: list[tuple[mat | arr | QuantumObject, list[int]]]
    ):
        if len(postselections) > 0:
            systems_postselections = []
            for postselection in postselections:
                num_systems = count_systems(
                    extract_representation(postselection[0]), self.dim
                )
                if len(postselection[1]) != num_systems:
                    raise ValueError(
                        """Mismatch between the postselection operator's calculated size and the number of its specified targets."""
                    )
                systems_postselections += sorted(postselection[1])
            systems_postselections = list(set(systems_postselections))
            for k in systems_postselections:
                if k not in self.systems:
                    raise ValueError(
                        """At least one of the postselection's target systems does not exist."""
                    )
            check_systems_conflicts(
                self.systems_traces, systems_postselections, self.systems_postselections
            )
            for operator, targets in postselections:
                if hasattr(operator, "_substitutions") is True:
                    self.substitutions += list(operator.substitutions)
                if hasattr(operator, "_symbols") is True:
                    self.symbols |= dict(operator.symbols)
        self._postselections = postselections

    @property
    def numerical(self) -> bool:
        """Whether to cast the elements of the circuit's output matrices as floating-point values or exact values."""
        return self._numerical

    @numerical.setter
    def numerical(self, numerical: bool):
        self._numerical = numerical

    @property
    def array(self) -> bool:
        """Whether to cast the circuit's output matrices as NumPy arrays or SymPy matrices."""
        return self._array

    @array.setter
    def array(self, array: bool):
        self._array = array

    @property
    def dtype(self) -> type[num]:
        """The data type to which the values in the array representations of the circuit's output matrices are cast.
        Only applies when :python:`self.numerical` and :python:`self.array` are both :python:`True`.
        """
        return self._dtype

    @dtype.setter
    def dtype(self, dtype: type[num]):
        self._dtype = dtype

    @property
    def traces(self) -> list[int]:
        """The numerical indices of the subsystems to be traced over."""
        return self._traces

    @traces.setter
    def traces(self, traces: list[int]):
        systems_traces = flatten_list([traces])
        for k in systems_traces:
            if k not in self.systems:
                raise ValueError(
                    """At least one of the partial trace target systems does not exist."""
                )
        check_systems_conflicts(
            systems_traces, self.systems_traces, self.systems_postselections
        )
        self._traces = traces

    @property
    def systems_traces(self) -> list[int]:
        """The indices of the systems to be traced over."""
        return self.traces

    @property
    def systems_postselections(self) -> list[int]:
        """The indices of the systems to be postselected."""
        systems_postselections = []
        for postselection in self.postselections:
            systems_postselection = sorted(postselection[1])
            systems_postselections += systems_postselection
        return list(set(systems_postselections))

    @property
    def systems_removed(self) -> list[int]:
        """The indices of all of the systems targeted by the :python:`traces` and :python:`postselections` properties."""
        return flatten_list(self.systems_traces + self.systems_postselections)

    @property
    def num_systems_inputs(self) -> int:
        """The total number of systems spanned by the circuit's input states."""
        num_systems_inputs = 0
        for state in self.inputs:
            num_systems_inputs += state.num_systems
        return num_systems_inputs

    @property
    def num_systems_gates(self) -> int:
        """The total number of systems spanned by the circuit's gates."""
        num_systems_gates = []
        for gate in self.gates:
            num_systems_gates.append(gate.num_systems)
        if len(num_systems_gates) > 0:
            num_systems_gates = [max(num_systems_gates)]
        else:
            num_systems_gates = [0]
        return num_systems_gates[0]

    @property
    def num_systems_gross(self) -> int:
        """The total number of systems spanned by the circuit's states and gates prior to any system reduction (post-processing, i.e., traces and postselections)."""
        return max(self.num_systems_inputs, self.num_systems_gates)

    @property
    def num_systems_net(self) -> int:
        """The total number of systems spanned by the circuit's states and gates after any system reduction (post-processing, i.e., traces and postselections)."""
        num_systems_net = self.num_systems_gross - len(self.systems_removed)
        return num_systems_net

    @property
    def num_systems(self) -> int:
        """Alias for :python:`num_systems_gross`."""
        return self.num_systems_gross

    @property
    def num_systems_removed(self) -> int:
        """The total number of systems removed via system reduction (post-processing, i.e., traces and postselections)."""
        return len(self.systems_removed)

    @property
    def num_systems_respecting(self) -> int:
        """The total number of systems spanned by the circuit's chronology-respecting (CR) states and gates prior to any system reduction (post-processing, i.e., traces and postselections).
        Of course, in an ordinary quantum circuit (without CTCs), every system is technically chronology-respecting. This property is therefore used to simply provide compatibility with the :py:class:`~qhronology.quantum.prescriptions.QuantumCTC` class (and its descendents).
        """
        try:
            num_systems_respecting = len(self.systems_respecting)
        except:
            num_systems_respecting = self.num_systems_gross
        return num_systems_respecting

    @property
    def systems(self) -> list[int]:
        """An ordered list of the numerical indices of the circuit's systems."""
        return [k for k in range(0, self.num_systems)]

    @property
    def dim(self) -> int:
        """The dimensionality of the circuit.
        Calculated from its states and gates, and so all must have the same value."""
        dim = None
        dim_input = None
        if self.inputs != []:
            dims_input = []
            for state in self.inputs:
                dims_input.append(state.dim)
            dim_input = list(set(dims_input))
            if len(dim_input) != 1:
                raise ValueError(
                    """One or more of the input states has mismatching dimensionality."""
                )
            dim_input = dim_input[0]
            dim = dim_input
        dim_gate = None
        if self.gates != []:
            dims_gates = []
            for gate in self.gates:
                dims_gates.append(gate.dim)
            dim_gate = list(set(dims_gates))
            if len(dim_gate) != 1:
                raise ValueError(
                    """One or more of the gates has mismatching dimensionality."""
                )
            dim_gate = dim_gate[0]
            dim = dim_gate
        if dim_input is not None and dim_gate is not None:
            if dim_input != dim_gate:
                raise ValueError(
                    """One or more of the gates has dimensionality different to that of the input state(s)."""
                )
        return dim

    @property
    def input_is_vector(self) -> bool:
        """Whether all states in :python:`inputs` are vector states."""
        is_vector = False
        if all(state.is_vector for state in self.inputs):
            is_vector = True
        return is_vector

    @property
    def gate_is_linear(self) -> bool:
        """Whether all gates are linear (i.e., not measurement operations)."""
        is_linear = True
        if any(gate.family == Families.METER.value for gate in self.gates):
            is_linear = False
        return is_linear

    @property
    def post_is_vector(self) -> bool:
        """Whether any traces or non-vector postselections exist in the circuit's post-processing (trace and postselection) stage."""
        is_vector = True
        if len(self.systems_traces) != 0:
            is_vector = False
        if len(self.systems_postselections) != 0:
            for postselection in self.postselections:
                if (
                    matrix_form(extract_representation(postselection[0]))
                    != Forms.VECTOR.value
                ):
                    is_vector = False
        return is_vector

    @property
    def output_is_vector(self) -> bool:
        """Whether or not the output from the entire circuit is a vector state."""
        is_vector = True
        if (
            all(
                boolean is True
                for boolean in [
                    self.input_is_vector,
                    self.gate_is_linear,
                    self.post_is_vector,
                ]
            )
            is False
        ):
            is_vector = False
        return is_vector

    def eq(self, other: Any) -> bool:  # A == B
        """Test for equality between the circuit's output state (:python:`A`) and :python:`other` (:python:`B`).
        This is achieved by performing an element-wise comparison of their matrix representations.
        Corresponds to the statement :python:`A == B`.
        """
        if hasattr(other, "output"):
            return self.output() == other.output(numerical=self.numerical, array=self.array, dtype=self.dtype)
        else:
            try:
                other = cast(other, numerical=self.numerical, array=self.array, dtype=self.dtype)
            except:
                return False
            else:
                return self.output() == other

    def __eq__(self, other: Any) -> bool:
        return self.eq(other)

    def ne(self, other: Any) -> bool:  # A != B
        """Test for inequality between the circuit's output state (:python:`A`) and :python:`other` (:python:`B`).
        This is achieved by performing an element-wise comparison of their matrix representations.
        Corresponds to the statement :python:`A != B`.
        """
        return not self.eq(other)

    def __ne__(self, other: Any) -> bool:
        return self.ne(other)

    def contains(self, item: Any) -> bool:  # B in A
        """Test if the element :python:`item` (:python:`B`) is in the matrix representation of the circuit's output state (:python:`A`).
        Corresponds to the statement :python:`B in A`.
        """
        return item in self.output()

    def __contains__(self, item: Any) -> bool:
        return self.contains(item)

    def getitem(self, index: int) -> num | expr:  # A[B]
        """Return the element in the matrix representation of the circuit's output state (:python:`A`) located at the index :python:`index` (:python:`B`).
        Corresponds to the list access :python:`A[B]`.
        """
        return self.output()[index]

    def __getitem__(self, index: int) -> num | expr:
        return self.getitem(index)

    def and_(self, other: QuantumCircuit) -> QuantumCircuit:  # A & B
        """Compose the circuit (:math:`A`) with :python:`other` (:math:`B`) by combining them with a tensor product.
        Corresponds to the operation :python:`A & B`.
        This method is equivalent to both :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.or_` and :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.xor_` and their respective operations.
        """
        A = copy.deepcopy(self)
        B = copy.deepcopy(other)
        zero_state = QuantumState(
            form=Forms.VECTOR.value,
            kind=Kinds.PURE.value,
            spec=[(1, [0])],
            dim=self.dim,
            numerical=self.numerical,
            array=self.array,
            dtype=self.dtype,
            symbols=dict(),
            substitutions=[],
            simplification=False,
            conjugation=False,
            norm=False,
            label="0",
            notation=None,
            debug=False,
        )
        B_traces = [trace + A.num_systems for trace in B.traces]
        B_postselections = [
            (postselection[0], [i + A.num_systems for i in postselection[1]])
            for postselection in B.postselections
        ]

        gate_compositions = []
        for gate_A, gate_B in zip_longest(A.gates, B.gates):
            if gate_A is None:
                if isinstance(gate_B, GateInterleave):
                    for i, g in enumerate(gate_B.gates):
                        gate_B.gates[i].num_systems += A.num_systems
                        gate_B.gates[i].targets = [
                            target + A.num_systems for target in g.targets
                        ]
                        gate_B.gates[i].controls = [
                            control + A.num_systems for control in g.controls
                        ]
                        gate_B.gates[i].anticontrols = [
                            anticontrol + A.num_systems for anticontrol in g.anticontrols
                        ]
                elif isinstance(gate_B, GateStack):
                    gate_B.gates[0].num_systems += A.num_systems
                    gate_B.gates[0].targets = [
                        target + A.num_systems for target in gate_B.gates[0].targets
                    ]
                    gate_B.gates[0].controls = [
                        control + A.num_systems for control in gate_B.gates[0].controls
                    ]
                    gate_B.gates[0].anticontrols = [
                        anticontrol + A.num_systems for anticontrol in gate_B.gates[0].anticontrols
                    ]
                else:
                    gate_B.num_systems += A.num_systems
                    gate_B.targets = [
                        target + A.num_systems for target in gate_B.targets
                    ]
                    gate_B.controls = [
                        control + A.num_systems for control in gate_B.controls
                    ]
                    gate_B.anticontrols = [
                        anticontrol + A.num_systems for anticontrol in gate_B.anticontrols
                    ]
                gate_compositions.append(gate_B)
            elif gate_B is None:
                gate_compositions.append(gate_A)
            else:
                gate_compositions.append(GateStack(gate_A, gate_B))

        return QuantumCircuit(
            inputs=A.inputs
            + [zero_state] * (self.num_systems_respecting - self.num_systems_inputs)
            + B.inputs,
            gates=gate_compositions,
            traces=A.traces + B_traces,
            postselections=A.postselections + B_postselections,
            numerical=A.numerical | B.numerical,
            array=A.array | B.array,
            dtype=A.dtype if A.dtype == B.dtype else None,
            symbols=A.symbols | B.symbols,
            substitutions=A.substitutions + B.substitutions,
            simplification=A.simplification | B.simplification,
        )

    def __and__(self, other: QuantumCircuit) -> QuantumCircuit:
        return self.and_(other)

    def mul(self, other: QuantumCircuit) -> QuantumCircuit:  # A * B
        """Compose the circuit (:math:`A`) with :python:`other` (:math:`B`) by combining them sequentially with a matrix product.
        Corresponds to the operation :python:`A * B`.
        This method is equivalent to :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.matmul` and its respective operation.
        """
        A = copy.deepcopy(self)
        B = copy.deepcopy(other)
        A.gates += B.gates
        A.traces += B.traces
        A.postselections += B.postselections
        A.symbols |= B.symbols
        A.substitutions += B.substitutions
        return A

    def __mul__(self, other: QuantumCircuit) -> QuantumCircuit:
        return self.mul(other)

    def matmul(self, other: QuantumCircuit) -> QuantumCircuit:  # A @ B
        """Compose the circuit (:math:`A`) with :python:`other` (:math:`B`) by combining them sequentially with a matrix product.
        Corresponds to the operation :python:`A @ B`.
        This method is equivalent to :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.mul` and its respective operation. See :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.mul` for usage examples.
        """
        return self.mul(other)

    def __matmul__(self, other: QuantumCircuit) -> QuantumCircuit:
        return self.matmul(other)

    def or_(self, other: QuantumCircuit) -> QuantumCircuit:  # A | B
        """Compose the circuit (:math:`A`) with :python:`other` (:math:`B`) by combining them with a tensor product.
        Corresponds to the operation :python:`A | B`.
        This method is equivalent to both :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.and_` and :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.xor_` and their respective operations. See :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.and_` for usage examples.
        """
        return self.and_(other)

    def __or__(self, other: QuantumCircuit) -> QuantumCircuit:
        return self.or_(other)

    def xor_(self, other: QuantumCircuit) -> QuantumCircuit:  # A ^ B
        """Compose the circuit (:math:`A`) with :python:`other` (:math:`B`) by combining them with a tensor product.
        Corresponds to the operation :python:`A ^ B`.
        This method is equivalent to both :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.and_` and :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.or_` and their respective operations. See :py:meth:`~qhronology.quantum.circuits.QuantumCircuit.and_` for usage examples.
        """
        return self.and_(other)

    def __xor__(self, other: QuantumCircuit) -> QuantumCircuit:
        return self.xor_(other)

    def input(
        self,
        merge: bool | None = None,
        numerical: bool | None = None,
        array: bool | None = None,
        dtype: type[num] | None = None,
        substitutions: list[tuple[num | expr | str, num | expr | str]] | None = None,
        simplification: bool | None = None,
        conjugation: bool | None = None,
        norm: bool | num | expr | str | None = None,
        label: str | None = None,
        notation: str | None = None,
        debug: bool | None = None,
    ) -> QuantumState:
        """Construct the composite input state of the quantum circuit as a :py:class:`~qhronology.quantum.states.QuantumState` instance.

        This is computed as the tensor product of the individual states in the order in which they appear in the :python:`inputs` property.

        Is a vector state only when all of the component states are vectors.

        Arguments
        ---------
        merge : bool
            Whether to merge the labels of the individual quantum states into a single product, separated by :python:`"⊗"` operators, prior to any notational processing.
            Only relevant when all states are vectors.
            Defaults to :python:`True`.
        numerical : bool
            Whether to cast the state's matrix elements as floating-point values (:python:`True`) (if possible) or exact values (:python:`False`).
            Defaults to the value of :python:`self.numerical`.
        array : bool
            Whether to cast the state's matrix as a NumPy array (:python:`True`) or SymPy matrix (:python:`False`).
            Defaults to the value of :python:`self.array`.
        dtype : type[num]
            The data type to which the values in the state's array representation are cast.
            Only applies when :python:`numerical` and :python:`array` are both :python:`True`.
            Defaults to the value of :python:`self.dtype`.
        substitutions : list[tuple[num | expr | str, num | expr | str]]
            Algebraic substitutions to be applied to the state.
            Defaults to the value of :python:`self.substitutions`.
        simplification : bool
            Whether to perform mathematical simplification on the state.
            If :python:`False`, does not simplify.
            Defaults to the value of :python:`self.simplification`.
        conjugation : bool
            Whether to perform Hermitian conjugation on the state.
            If :python:`False`, does not conjugate.
            Defaults to :python:`False`.
        norm : bool | num | expr | str
            The value to which the state is normalized.
            If :python:`True`, normalizes to a value of :math:`1`.
            If :python:`False`, does not normalize.
            Defaults to :python:`False`.
        label : str
            The unformatted string used to represent the state in mathematical expressions.
            Must have a non-zero length.
            Defaults to :python:`"⊗".join([state.label for state in self.inputs])`.
        notation : str
            The formatted string used to represent the state in mathematical expressions.
            When not :python:`None`, overrides the value passed to :python:`label`.
            Must have a non-zero length.
            Not intended to be set by the user in most cases.
            Defaults to :python:`"⊗".join([state.notation for state in self.inputs])` if :python:`label` is :python:`None` and either :python:`merge` is :python:`False` or the input states are all vectors, else :python:`None`.
        debug : bool
            Whether to print the internal state (held in :python:`matrix`) on change.
            If :python:`False`, does not print.
            Defaults to :python:`False`.

        Returns
        -------
        QuantumState
            The circuit's total input state as a :py:class:`~qhronology.quantum.states.QuantumState` instance.

        Note
        ----
        Passing a value of :python:`False` to the :python:`merge` argument results in a state whose :python:`notation` is fixed and incompatible with any subsequent changes (including densification).
        This behaviour may be improved in the future.
        """
        inputs = copy.deepcopy(self.inputs)
        numerical = self.numerical if numerical is None else numerical
        array = self.array if array is None else array
        array_intermediate = True if numerical is True else False
        dtype = self.dtype if dtype is None else dtype

        # Autofill with zero states as necessary.
        zero_state = QuantumState(
            form=Forms.VECTOR.value,
            kind=Kinds.PURE.value,
            spec=[(1, [0])],
            dim=self.dim,
            numerical=numerical,
            array=array_intermediate,
            dtype=dtype,
            symbols=dict(),
            substitutions=[],
            simplification=False,
            conjugation=False,
            norm=False,
            label="0",
            notation=None,
            debug=False,
        )
        for _ in range(0, self.num_systems_respecting - self.num_systems_inputs):
            inputs.append(zero_state)

        merge = True if merge is None else merge
        substitutions = self.substitutions if substitutions is None else substitutions
        form = Forms.MATRIX.value
        kind = Kinds.MIXED.value
        if self.input_is_vector is True:
            form = Forms.VECTOR.value
            kind = Kinds.PURE.value
        else:
            for state in inputs:
                state.densify()

        # TODO:
        # This is one of only two places (the other being QuantumCTC's input() method) where such label/notation combining occurs for states, and it does not extend properly to cases where states are combined further or densification is performed.
        # Therefore, need to upgrade QuantumObject functionality to allow for multiple labels to be stored, each with their own form/kind specification.
        if label is None and (
            (merge is False and self.input_is_vector is True)
            or self.input_is_vector is False
        ):
            notation = (
                "⊗".join([state.notation for state in inputs])
                if notation is None
                else notation
            )
        label = "⊗".join([state.label for state in inputs]) if label is None else label

        inputs = [
            state.output(numerical=numerical, array=array_intermediate, dtype=dtype)
            for state in inputs
        ]
        input_state = tensor_product(*inputs)

        input_state = QuantumState(
            spec=input_state,
            form=form,
            kind=kind,
            dim=self.dim,
            numerical=numerical,
            array=array_intermediate,
            dtype=dtype,
            symbols=self.symbols,
            substitutions=substitutions,
            simplification=False,
            conjugation=False,
            norm=False,
            label=None,
            notation=None,
            debug=False,
        )

        # Simplification
        simplification = self.simplification if simplification is None else simplification
        if simplification is True:
            input_state.simplify()

        input_state = QuantumState(
            form=form,
            kind=kind,
            spec=input_state.output(numerical=numerical, array=array_intermediate, dtype=dtype),
            numerical=numerical,
            array=array,
            dtype=dtype,
            dim=self.dim,
            symbols=self.symbols,
            substitutions=substitutions,
            simplification=simplification,
            conjugation=conjugation,
            norm=norm,
            label=label,
            notation=notation,
            debug=debug,
        )

        return input_state

    def gate(
        self,
        numerical: bool | None = None,
        array: bool | None = None,
        dtype: type[num] | None = None,
        substitutions: list[tuple[num | expr | str, num | expr | str]] | None = None,
        simplification: bool | None = None,
        conjugation: bool | None = None,
        exponent: num | expr | str | None = None,
        label: str | None = None,
        notation: str | None = None,
    ) -> QuantumGate:
        """Construct the combined gate describing the total sequence of gates in the quantum circuit as a :py:class:`~qhronology.quantum.gates.QuantumGate` instance.

        This is computed as the matrix product of the individual gates in the reverse order in which they appear in the :python:`gates` property.

        Arguments
        ---------
        numerical : bool
            Whether to cast the gate's matrix elements as floating-point values (:python:`True`) (if possible) or exact values (:python:`False`).
            Defaults to the value of :python:`self.numerical`.
        array : bool
            Whether to cast the gate's matrix as a NumPy array (:python:`True`) or SymPy matrix (:python:`False`).
            Defaults to the value of :python:`self.array`.
        dtype : type[num]
            The data type to which the values in the gate's array representation are cast.
            Only applies when :python:`numerical` and :python:`array` are both :python:`True`.
            Defaults to the value of :python:`self.dtype`.
        substitutions : list[tuple[num | expr | str, num | expr | str]]
            Algebraic substitutions to be applied to the gate.
            Defaults to the value of :python:`self.substitutions`.
        simplification : bool
            Whether to perform mathematical simplification on the gate.
            If :python:`False`, does not simplify.
            Defaults to the value of :python:`self.simplification`.
        conjugation : bool
            Whether to perform Hermitian conjugation on the gate when it is called.
            If :python:`False`, does not conjugate.
            Defaults to :python:`False`.
        exponent : num | expr | str
            A numerical or string representation of a scalar value to which gate's operator (residing on :python:`targets`) is exponentiated.
            Must be a non-negative integer.
            Defaults to :python:`1`.
        label : str
            The unformatted string used to represent the gate in mathematical expressions.
            Defaults to :python:`"U"`.
        notation : str
            The formatted string used to represent the gate in mathematical expressions.
            When not :python:`None`, overrides the value passed to :python:`label`.
            Not intended to be set by the user in most cases.
            Defaults to :python:`None`.

        Returns
        -------
        QuantumGate
            The matrix or vector representation of the circuit's total gate sequence.

        Note
        ----
        This construction excludes measurement gates as they do not have a corresponding matrix representation.
        """
        numerical = self.numerical if numerical is None else numerical
        array = self.array if array is None else array
        array_intermediate = True if numerical is True else False
        dtype = self.dtype if dtype is None else dtype

        spec = generate_identity(
            self.dim**self.num_systems_gross,
            numerical=numerical,
            array=array_intermediate,
            dtype=dtype,
        )
        for gate in self.gates:
            gate = copy.deepcopy(gate)
            gate.num_systems = self.num_systems_gross
            spec = matrix_multiplication(
                gate.output(numerical=numerical, array=array_intermediate, dtype=dtype), spec
            )

        spec = symbolize_expression(spec, self.symbols_list)

        # Substitutions
        substitutions = self.substitutions if substitutions is None else substitutions
        substitutions = symbolize_substitutions(substitutions, self.symbols_list)
        spec = apply_substitutions(spec, substitutions)

        # Simplification
        simplification = self.simplification if simplification is None else simplification
        if simplification is True:
            spec = recursively_simplify(spec, substitutions)

        gate_total = QuantumGate(
            spec=spec,
            targets=self.systems,
            controls=[],
            anticontrols=[],
            num_systems=self.num_systems,
            dim=self.dim,
            numerical=numerical,
            array=array,
            dtype=dtype,
            symbols=self.symbols,
            substitutions=substitutions,
            simplification=simplification,
            conjugation=conjugation,
            exponent=exponent,
            coefficient=1,
            label=label,
            notation=notation,
        )

        return gate_total

    def matrix(
        self,
        numerical: bool | None = None,
        array: bool | None = None,
        dtype: type[num] | None = None,
    ) -> mat | arr:
        """Compute the unprocessed matrix representation of the circuit's total output state.

        Arguments
        ---------
        numerical : bool
            Whether to cast the matrix elements as floating-point values (:python:`True`) (if possible) or exact values (:python:`False`).
            Defaults to the value of :python:`self.numerical`.
        array : bool
            Whether to cast the matrix as a NumPy array (:python:`True`) or SymPy matrix (:python:`False`).
            Defaults to the value of :python:`self.array`.
        dtype : type[num]
            The data type to which the values in the matrix's array representation are cast.
            Only applies when :python:`numerical` and :python:`array` are both :python:`True`.
            Defaults to the value of :python:`self.dtype`.

        Returns
        -------
        mat | arr
            The unprocessed matrix representation of the circuit's output state.
        """
        numerical = self.numerical if numerical is None else numerical
        array = self.array if array is None else array
        array_intermediate = True if numerical is True else False
        dtype = self.dtype if dtype is None else dtype

        input_state = self.input(numerical=numerical, array=array_intermediate, dtype=dtype).output()
        if self.gate_is_linear is True:
            gate_total = self.gate(
                numerical=numerical, array=array_intermediate, dtype=dtype
            ).output()
            if self.input_is_vector is True:
                output_state = matrix_multiplication(gate_total, input_state)
            else:
                output_state = matrix_multiplication(
                    gate_total, input_state, conjugate_transpose(gate_total)
                )
        else:  # Gate in non-linear and non-unitary, so any vector purity is destroyed.
            output_state = densify(input_state)
            for gate in self.gates:
                gate = copy.deepcopy(gate)
                gate.num_systems = self.num_systems_gross
                if hasattr(gate, "_observable") is True:
                    pre_measurement_state = output_state
                    post_measurement_state = generate_zeros(
                        self.dim**self.num_systems_gross,
                        numerical=numerical,
                        array=array_intermediate,
                        dtype=dtype,
                    )
                    if gate.observable is False:
                        for matrix_measurement_operator in gate.matrices(
                            numerical=numerical, array=array_intermediate, dtype=dtype
                        ):
                            matrix_measurement_operator = cast(
                                matrix_measurement_operator,
                                numerical=numerical,
                                array=array_intermediate,
                                dtype=dtype,
                            )
                            post_measurement_state = (
                                post_measurement_state
                                + matrix_multiplication(
                                    densify(matrix_measurement_operator),
                                    pre_measurement_state,
                                    conjugate_transpose(
                                        densify(matrix_measurement_operator)
                                    ),
                                )
                            )
                    else:
                        for matrix_measurement_operator in gate.matrices(
                            numerical=numerical, array=array_intermediate, dtype=dtype
                        ):
                            matrix_measurement_operator = cast(
                                matrix_measurement_operator,
                                numerical=numerical,
                                array=array_intermediate,
                                dtype=dtype,
                            )
                            post_measurement_state = (
                                post_measurement_state
                                + matrix_multiplication(
                                    densify(matrix_measurement_operator),
                                    pre_measurement_state,
                                ).trace()
                                * densify(matrix_measurement_operator)
                            )
                    output_state = post_measurement_state
                else:
                    gate_matrix = gate.output(
                        substitutions=[], numerical=numerical, array=array_intermediate, dtype=dtype
                    )
                    output_state = matrix_multiplication(
                        gate_matrix, output_state, conjugate_transpose(gate_matrix)
                    )

        return cast(output_state, numerical=numerical, array=array, dtype=dtype)

    def output(
        self,
        numerical: bool | None = None,
        array: bool | None = None,
        dtype: type[num] | None = None,
        substitutions: list[tuple[num | expr | str, num | expr | str]] | None = None,
        simplification: bool | None = None,
        conjugation: bool | None = None,
        norm: bool | num | expr | str | None = None,
        postprocess: bool | None = None,
    ) -> mat | arr:
        """Compute the matrix representation of the circuit's output state (including any post-processing, i.e., traces and postselections).

        Arguments
        ---------
        numerical : bool
            Whether to cast the matrix elements as floating-point values (:python:`True`) (if possible) or exact values (:python:`False`).
            Defaults to the value of :python:`self.numerical`.
        array : bool
            Whether to cast the matrix as a NumPy array (:python:`True`) or SymPy matrix (:python:`False`).
            Defaults to the value of :python:`self.array`.
        dtype : type[num]
            The data type to which the values in the matrix's array representation are cast.
            Only applies when :python:`numerical` and :python:`array` are both :python:`True`.
            Defaults to the value of :python:`self.dtype`.
        substitutions : list[tuple[num | expr | str, num | expr | str]]
            Algebraic substitutions to be applied to the state.
            Defaults to the value of :python:`self.substitutions`.
        simplification : bool
            Whether to perform mathematical simplification on the state.
            If :python:`False`, does not simplify.
            Defaults to the value of :python:`self.simplification`.
        conjugation : bool
            Whether to perform Hermitian conjugation on the state.
            If :python:`False`, does not conjugate.
            Defaults to :python:`False`.
        norm : bool | num | expr | str
            The value to which the state is normalized.
            If :python:`True`, normalizes to a value of :math:`1`.
            If :python:`False`, does not normalize.
            Defaults to :python:`False`.
        postprocess : bool
            Whether to post-process the state (i.e., perform the circuit's traces and postselections).
            Defaults to :python:`True`.

        Returns
        -------
        mat | arr
            The processed matrix representation of the circuit's output state.
        """
        numerical = self.numerical if numerical is None else numerical
        array = self.array if array is None else array
        array_intermediate = True if numerical is True else False
        dtype = self.dtype if dtype is None else dtype

        substitutions = self.substitutions if substitutions is None else substitutions
        output_state = self.matrix(numerical=numerical, array=array_intermediate, dtype=dtype)
        form = Forms.MATRIX.value
        kind = Kinds.MIXED.value
        if self.input_is_vector is True:
            form = Forms.VECTOR.value
            kind = Kinds.PURE.value
        if self.gate_is_linear is False:
            form = Forms.MATRIX.value
            kind = Kinds.MIXED.value

        output_state = QuantumState(
            spec=output_state,
            form=form,
            kind=kind,
            dim=self.dim,
            numerical=numerical,
            array=array_intermediate,
            dtype=dtype,
            symbols=self.symbols,
            substitutions=substitutions,
            simplification=False,
            conjugation=False,
            norm=False,
            label=None,
            notation=None,
            debug=False,
        )

        postprocess = True if postprocess is None else postprocess
        if postprocess is True:
            systems_removed = []

            # Partial traces
            traces = adjust_targets(self.systems_traces, systems_removed)
            output_state.partial_trace(targets=traces)
            systems_removed += traces

            # Postselections
            for postselection in self.postselections:
                systems_postselection = sorted(postselection[1])
                targets_postselection = adjust_targets(systems_postselection, systems_removed)
                output_state.postselect(
                    postselections=[(postselection[0], targets_postselection)]
                )
                systems_removed += systems_postselection

            if self.post_is_vector is False:
                form = Forms.MATRIX.value
                kind = Kinds.MIXED.value

        # Normalization
        norm = False if norm is None else norm
        norm = 1 if norm is True else norm
        if norm is not False:
            output_state.normalize(norm)

        # Simplification
        simplification = self.simplification if simplification is None else simplification
        if simplification is True:
            output_state.simplify()

        # Conjugation
        conjugation = False if conjugation is None else conjugation
        if conjugation is True:
            output_state.dagger()

        output_state = QuantumState(
            spec=output_state.output(numerical=numerical, array=array_intermediate, dtype=dtype),
            form=form,
            kind=kind,
            dim=self.dim,
            numerical=numerical,
            array=array_intermediate,
            dtype=dtype,
            symbols=self.symbols,
            substitutions=substitutions,
            simplification=simplification,
            conjugation=False,
            norm=False,
            label=None,
            notation=None,
            debug=False,
        )

        return output_state.output(numerical=numerical, array=array, dtype=dtype)

    def state(
        self,
        numerical: bool | None = None,
        array: bool | None = None,
        dtype: type[num] | None = None,
        substitutions: list[tuple[num | expr | str, num | expr | str]] | None = None,
        simplification: bool | None = None,
        conjugation: bool | None = None,
        norm: bool | num | expr | str | None = None,
        label: str | None = None,
        notation: str | None = None,
        traces: list[int] | None = None,
        postprocess: bool | None = None,
        debug: bool | None = None,
    ) -> QuantumState:
        """Compute the circuit's output state (including any post-processing, i.e., traces and postselections) as a :py:class:`~qhronology.quantum.states.QuantumState` instance.

        Arguments
        ---------
        numerical : bool
            Whether to cast the state's matrix elements as floating-point values (:python:`True`) (if possible) or exact values (:python:`False`).
            Defaults to the value of :python:`self.numerical`.
        array : bool
            Whether to cast the state's matrix as a NumPy array (:python:`True`) or SymPy matrix (:python:`False`).
            Defaults to the value of :python:`self.array`.
        dtype : type[num]
            The data type to which the values in the state's array representation are cast.
            Only applies when :python:`numerical` and :python:`array` are both :python:`True`.
            Defaults to the value of :python:`self.dtype`.
        substitutions : list[tuple[num | expr | str, num | expr | str]]
            Algebraic substitutions to be applied to the state.
            Defaults to the value of :python:`self.substitutions`.
        simplification : bool
            Whether to perform mathematical simplification on the state.
            If :python:`False`, does not simplify.
            Defaults to the value of :python:`self.simplification`.
        conjugation : bool
            Whether to perform Hermitian conjugation on the state.
            If :python:`False`, does not conjugate.
            Defaults to :python:`False`.
        norm : bool | num | expr | str
            The value to which the state is normalized.
            If :python:`True`, normalizes to a value of :math:`1`.
            If :python:`False`, does not normalize.
            Defaults to :python:`False`.
        label : str
            The unformatted string used to represent the state in mathematical expressions.
            Must have a non-zero length.
            Defaults to :python:`"ρ"` (if :python:`form == "matrix"`) or :python:`"ψ"` (if :python:`form == "vector"`).
        notation : str
            The formatted string used to represent the state in mathematical expressions.
            When not :python:`None`, overrides the value passed to :python:`label`.
            Must have a non-zero length.
            Not intended to be set by the user in most cases.
            Defaults to :python:`None`.
        traces : list[int]
            A list of indices of the systems (relative to the entire circuit) on which to perform partial traces.
            Performed regardless of the value of :python:`postprocess`.
            Defaults to :python:`[]`.
        postprocess : bool
            Whether to post-process the state (i.e., perform the circuit's traces and postselections).
            Defaults to :python:`True`.
        debug : bool
            Whether to print the internal state (held in :python:`matrix`) on change.
            If :python:`False`, does not print.
            Defaults to :python:`False`.

        Returns
        -------
        QuantumState
            The circuit's output state as a :py:class:`~qhronology.quantum.states.QuantumState` instance.
        """
        numerical = self.numerical if numerical is None else numerical
        array = self.array if array is None else array
        array_intermediate = True if numerical is True else False
        dtype = self.dtype if dtype is None else dtype
        substitutions = self.substitutions if substitutions is None else substitutions
        simplification = self.simplification if simplification is None else simplification
        traces = [] if traces is None else traces
        postprocess = True if postprocess is None else postprocess

        form = Forms.MATRIX.value
        kind = Kinds.MIXED.value
        if self.input_is_vector is True:
            form = Forms.VECTOR.value
            kind = Kinds.PURE.value
        if self.gate_is_linear is False:
            form = Forms.MATRIX.value
            kind = Kinds.MIXED.value
        if postprocess is True:
            traces = list(set(traces) - set(self.systems_removed))
            traces = adjust_targets(traces, self.systems_removed)
            if self.post_is_vector is False:
                form = Forms.MATRIX.value
                kind = Kinds.MIXED.value
        if len(traces) != 0:
            form = Forms.MATRIX.value
            kind = Kinds.MIXED.value

        matrix = self.output(
            numerical=numerical,
            array=array,
            dtype=dtype,
            substitutions=substitutions,
            simplification=simplification,
            conjugation=False,
            norm=norm,
            postprocess=postprocess,
        )

        state = QuantumState(
            spec=matrix,
            form=form,
            kind=kind,
            dim=self.dim,
            numerical=numerical,
            array=array,
            dtype=dtype,
            symbols=self.symbols,
            substitutions=substitutions,
            simplification=simplification,
            conjugation=conjugation,
            norm=False,
            label=label,
            notation=notation,
            debug=debug,
        )
        state.partial_trace(targets=traces)
        return state

    def measure(
        self,
        operators: list[mat | arr | QuantumObject],
        targets: list[int] | None = None,
        observable: bool | None = None,
        statistics: bool | None = None,
        numerical: bool | None = None,
        array: bool | None = None,
        dtype: type[num] | None = None,
    ) -> QuantumState | list[num | expr]:
        """Perform a quantum measurement on one or more systems (indicated in :python:`targets`) of the circuit's total output state.

        This occurs prior to any post-processing (i.e., traces and postselections).

        This method has two main modes of operation:

        - When :python:`statistics` is :python:`True`, the (reduced) state (:math:`\\op{\\rho}`) (residing on the systems indicated in :python:`targets`) is measured, and the set of resulting statistics is returned.
          This takes the form of an ordered list of values :math:`\\{p_i\\}_i` associated with each given operator, where:

          - :math:`p_i = \\trace[\\Kraus_i^\\dagger \\Kraus_i \\op{\\rho}]` (measurement probabilities)
            when :python:`observable` is :python:`False`
            :inlinelatex:`\\newline` (:python:`operators` is a list of Kraus operators or projectors :math:`\\Kraus_i`)
          - :math:`p_i = \\trace[\\op{\\Observable}_i \\op{\\rho}]` (expectation values)
            when :python:`observable` is :python:`True`
            :inlinelatex:`\\newline` (:python:`operators` is a list of observables :math:`\\op{\\Observable}_i`)

        - When :python:`statistics` is :python:`False`, the (reduced) state (:math:`\\op{\\rho}`) (residing on the systems indicated in :python:`targets`) is measured and mutated according to its predicted post-measurement form (i.e., the sum of all possible measurement outcomes).
          This yields the transformed states:

          - When :python:`observable` is :python:`False`:

          .. math:: \\op{\\rho}^\\prime = \\sum_i \\Kraus_i \\op{\\rho} \\Kraus_i^\\dagger

          - When :python:`observable` is :python:`True`:

          .. math::

             \\op{\\rho}^\\prime
                 = \\sum_i \\trace[\\op{\\Observable}_i \\op{\\rho}] \\op{\\Observable}_i

        In the case where :python:`operators` contains only a single item (:math:`\\Kraus`), and the current state (:math:`\\ket{\\psi}`) is a vector form, the transformation of the state is in accordance with the rule

        .. math::

           \\ket{\\psi^\\prime} = \\frac{\\Kraus \\ket{\\psi}}
               {\\sqrt{\\bra{\\psi} \\Kraus^\\dagger \\Kraus \\ket{\\psi}}}

        when :python:`observable` is :python:`False`. In all other mutation cases, the post-measurement state is a matrix, even if the pre-measurement state was a vector.

        The items in the list :python:`operators` can also be vectors (e.g., :math:`\\ket{\\xi_i}`), in which case each is converted into its corresponding operator matrix representation (e.g., :math:`\\ket{\\xi_i}\\bra{\\xi_i}`) prior to any measurements.

        Arguments
        ---------
        operators : list[mat | arr | QuantumObject]
            The operator(s) with which to perform the measurement.
            These would typically be a (complete) set of Kraus operators forming a POVM,
            a (complete) set of (orthogonal) projectors forming a PVM,
            or a set of observables constituting a complete basis for the relevant state space.
        targets : list[int]
            The numerical indices of the system(s) to be measured.
            They must be contiguous, and their number must match the number of systems spanned by all given operators.
            Indexing begins at :python:`0`.
            All other systems are discarded (traced over) in the course of performing the measurement.
        observable : bool
            Whether to treat the items in :python:`operators` as observables (as opposed to Kraus operators or projectors).
            Defaults to :python:`False`.
        statistics : bool
            Whether to return a list of probabilities (:python:`True`) or the post-measurement state (:python:`False`).
            Defaults to :python:`False`.
        numerical : bool
            Whether to cast the elements of the output object (post-measurement state or measurement probabilities) as floating-point values (:python:`True`) (if possible) or exact values (:python:`False`).
            Defaults to the value of :python:`self.numerical`.
        array : bool
            Whether to cast the post-measurement state's matrix as a NumPy array (:python:`True`) or SymPy matrix (:python:`False`).
            Defaults to the value of :python:`self.array`.
        dtype : type[num]
            The data type to which the values in the output object (post-measurement state or measurement probabilities) are cast.
            Only applies when :python:`numerical` and :python:`array` are both :python:`True`.
            Defaults to the value of :python:`self.dtype`.

        Returns
        -------
        list[num | expr]
            A list of probabilities corresponding to each operator given in :python:`operators`.
            Returned if :python:`statistics` is :python:`True`.
        QuantumState
            A quantum state that takes the form of the post-measurement probabilistic sum of all outcomes of measurements corresponding to each operator given in :python:`operators`.
            Returned if :python:`statistics` is :python:`False`.
        """
        statistics = False if statistics is None else statistics
        numerical = self.numerical if numerical is None else numerical
        array = self.array if array is None else array
        dtype = self.dtype if dtype is None else dtype

        state = self.state(postprocess=False, numerical=numerical, array=array, dtype=dtype)
        if statistics is True:
            state = state.measure(
                operators=operators,
                targets=targets,
                observable=observable,
                statistics=statistics,
            )
        else:
            state.measure(
                operators=operators,
                targets=targets,
                observable=observable,
                statistics=statistics,
            )
        return state

    def diagram(
        self,
        pad: tuple[int, int] | None = None,
        sep: tuple[int, int] | None = None,
        uniform_spacing: bool | None = None,
        force_separation: bool | None = None,
        style: str | None = None,
        visible: set[str] | None = None,
        return_string: bool | None = None,
    ) -> None | str:
        """Construct a diagram of the quantum circuit as a multiline string.

        Arguments
        ---------
        pad : tuple[int, int]
            A 2-tuple of non-negative integers specifying intra-gate padding (i.e., the horizontal and vertical interior paddings between the content at the centre of each gate (e.g., label) and its outer edge (e.g., block border).
            Defaults to :python:`(0, 0)`.
        sep : tuple[int, int]
            A 2-tuple of non-negative integers specifying inter-gate separation (i.e., the horizontal and vertical exterior separation distances between the edges of neighbouring gates.
            Defaults to :python:`(1, 1)`.
        uniform_spacing : bool
            Whether to uniformly space the gates horizontally such that the midpoint of each is equidistant from those of its neighbours.
            Defaults to :python:`False`.
        force_separation : bool
            Whether to force the horizontal gate separation to be exactly the value given in :python:`sep` for all gates in the circuit.
            When not :python:`False`, the value of :python:`uniform_spacing` is ignored.
            Defaults to :python:`False`.
        style : str
            A string specifying the style for the circuit visualization to take.
            Can be any of :python:`"ascii"`, :python:`"unicode"`, or :python:`"unicode_alt"`.
            Defaults to :python:`"unicode"`.
        visible : set[str]
            A set of strings specifying which components of the circuit to include in the visualization.
            Can contain any of :python:`"inputs"`, :python:`"gates"`, or :python:`"outputs"`.
            Defaults to :python:`{"inputs", "gates", "outputs"}`.
        return_string : bool
            Whether to return the assembled diagram as a multiline string.
            If :python:`False`, the string is printed (not returned).
            Defaults to :python:`False`.

        Returns
        -------
        None
            Returned if :python:`return_string` is :python:`False`.
        str
            The rendered circuit diagram. Returned if :python:`return_string` is :python:`True`.

        Note
        ----
        The quality of the semigraphical diagrams depends greatly on the typeface with which they are visualized. For best results, monospace (fixed-width) fonts with good Unicode coverage should be used.
        """
        pad = (0, 0) if pad is None else pad
        sep = (1, 1) if sep is None else sep
        # if isinstance(sep, tuple) is True:
        #     sep = {"upper": sep[1], "lower": sep[1], "left": sep[0], "right": sep[0]}
        uniform_spacing = False if uniform_spacing is None else uniform_spacing
        force_separation = False if force_separation is None else force_separation
        style = Styles.UNICODE.value if style is None else style
        visible = {"inputs", "gates", "outputs"} if visible is None else visible
        return_string = False if return_string is None else return_string

        cells_input = []

        if hasattr(self, "_systems_violating") is True:
            inputs_num_systems = [state.num_systems for state in self.inputs]
            boundaries = [
                sum(inputs_num_systems[0:i]) for i, num in enumerate(inputs_num_systems)
            ]
            for i, v in enumerate(self.systems_violating):
                for j, b in enumerate(boundaries):
                    if v <= boundaries[j]:
                        boundaries[j] += 1
            bonuses = list(
                range(
                    self.num_systems_inputs + self.num_systems_violating,
                    self.num_systems,
                )
            )
            states_inputs = copy.deepcopy(self.inputs)
            for system in self.systems:
                if system in self.systems_violating:
                    cells_input.append(
                        [
                            _Single(family=Families.WORMHOLE.value + "_PAST")
                            ._diagram_column(pad=pad, sep=sep, style=style)
                            .cells
                        ]
                    )
                else:
                    if system not in bonuses and system in boundaries:
                        state = states_inputs[0]
                        cells_input.append(
                            [
                                *state._diagram_column(
                                    pad=pad, sep=sep, style=style
                                ).cells
                            ]
                        )
                        states_inputs.pop(0)
                    else:
                        zero_state = QuantumState(
                            form=Forms.VECTOR.value,
                            kind=Kinds.PURE.value,
                            spec=[(1, [0])],
                            dim=self.dim,
                            symbols=dict(),
                            substitutions=[],
                            norm=1,
                            conjugation=False,
                            label="0",
                            notation=None,
                            debug=False,
                        )
                        cells_input.append(
                            [
                                zero_state._diagram_column(
                                    pad=pad, sep=sep, style=style
                                ).cells
                            ]
                        )
        else:
            for state in self.inputs:
                cells_input.append(
                    state._diagram_column(pad=pad, sep=sep, style=style).cells
                )
            for _ in range(0, self.num_systems - self.num_systems_inputs):
                zero_state = QuantumState(
                    form=Forms.VECTOR.value,
                    kind=Kinds.PURE.value,
                    spec=[(1, [0])],
                    dim=self.dim,
                    symbols=dict(),
                    substitutions=[],
                    norm=1,
                    conjugation=False,
                    label="0",
                    notation=None,
                    debug=False,
                )
                cells_input.append(
                    [zero_state._diagram_column(pad=pad, sep=sep, style=style).cells]
                )

        column_input = DiagramColumn(
            cells=flatten_list(cells_input),
            pad=(2, 0),
            section=Sections.INPUTS.value,
        )

        columns_gate = []
        for index_column, gate in enumerate(self.gates):
            gate = copy.deepcopy(gate)
            gate.num_systems = self.num_systems
            columns_gate.append(gate._diagram_column(pad=pad, sep=sep, style=style))

        cells_output = []
        for system in self.systems:
            if (
                hasattr(self, "_systems_violating") is True
                and system in self.systems_violating
            ):
                cells_output.append(
                    [
                        _Single(family=Families.WORMHOLE.value + "_FUTURE")
                        ._diagram_column(pad=pad, sep=sep, style=style)
                        .cells
                    ]
                )
            elif system in self.systems_traces:
                cells_output.append(
                    [
                        _Single(family=Families.TRACE.value)
                        ._diagram_column(pad=pad, sep=sep, style=style)
                        .cells
                    ]
                )
            elif system in self.systems_postselections:
                for postselection in self.postselections:
                    if system == min(flatten_list([postselection[1]])):
                        if hasattr(postselection[0], "_family") is True:
                            Postselection = postselection[0]
                            Postselection.family = Families.RSTICK.value
                            if (
                                matrix_shape(Postselection.matrix())
                                == Shapes.COLUMN.value
                            ):
                                Postselection.dagger()
                        else:
                            length = count_systems(
                                extract_representation(postselection[0]), self.dim
                            )
                            Postselection = QuantumState(
                                form=Forms.MATRIX.value,
                                kind=Kinds.MIXED.value,
                                spec=generate_identity(self.dim**length),
                                dim=self.dim,
                                symbols=dict(),
                                substitutions=[],
                                norm=1,
                                conjugation=False,
                                label="?",
                                notation=None,
                                family=Families.RSTICK.value,
                                debug=False,
                            )
                        cells_output.append(
                            [
                                Postselection._diagram_column(
                                    pad=pad, sep=sep, style=style
                                ).cells
                            ]
                        )
            else:
                cells_output.append(
                    [
                        _Single(family=Families.TERM.value)
                        ._diagram_column(pad=pad, sep=sep, style=style)
                        .cells
                    ]
                )

        column_output = []
        if len(self.gates) != 0 or self.num_systems_removed != 0:
            column_output = DiagramColumn(
                cells=flatten_list(cells_output),
                pad=(2, 0),
                section=Sections.OUTPUTS.value,
            )

        if len({"inputs", "input"} & visible) == 0:
            column_input = []
        if len({"gates", "gate"} & visible) == 0:
            columns_gate = []
        if len({"outputs", "output"} & visible) == 0:
            column_output = []

        grid = DiagramCircuit(
            columns=flatten_list([column_input, columns_gate, column_output])
        )
        if return_string is True:
            return grid.diagram(
                pad=pad,
                sep=sep,
                style=style,
                uniform_spacing=uniform_spacing,
                force_separation=force_separation,
                return_string=True,
            )
        else:
            grid.diagram(
                pad=pad,
                sep=sep,
                style=style,
                uniform_spacing=uniform_spacing,
                force_separation=force_separation,
                return_string=False,
            )

    def compactify(self):
        """Compactify the circuit's gate sequence.

        This is achieved by sliding the gates as far left as possible and subsequently merging neighbouring groups together into :py:class:`~qhronology.quantum.gates.GateInterleave` instances, thereby reducing the circuit's apparent length.

        Note that this transformation modifies the circuit's gate sequence (the :python:`gates` property) in-place.
        """
        circuit = copy.deepcopy(self)
        gates = copy.deepcopy(circuit.gates)
        # Convert all GateStack to GateInterleave
        # (Makes for *much* easier manipulation later on)
        for index, gate in enumerate(gates):
            if type(gate) is GateStack:
                sequence = [element for element in gate.gates]
                boundaries = [-1] + gate.boundaries
                for n, gate in enumerate(sequence):
                    sequence[n]._targets = [
                        target + boundaries[n] + 1
                        for target in sequence[n].targets
                    ]
                    sequence[n]._controls = [
                        control + boundaries[n] + 1
                        for control in sequence[n].controls
                    ]
                    sequence[n]._anticontrols = [
                        anticontrol + boundaries[n] + 1
                        for anticontrol in sequence[n].anticontrols
                    ]
                gates[index] = GateInterleave(
                    *sequence, merge=False, num_systems=self.num_systems
                )

        # Convert all to GateInterleave
        for index, gate in enumerate(gates):
            if isinstance(gate, GateInterleave) is False:
                gates[index] = GateInterleave(
                    gate, merge=False, num_systems=self.num_systems
                )

        # Create sequence as a list of lists of gates
        gates = [gate.gates for gate in gates]

        changing = True
        while changing is True:
            changing = False
            for index, gate in enumerate(gates):
                if index + 1 != len(gates):
                    systems_sets_left = [
                        list(gate.targets + gate.controls + gate.anticontrols)
                        for gate in gates[index]
                    ]
                    systems_sets_right = [
                        list(gate.targets + gate.controls + gate.anticontrols)
                        for gate in gates[index + 1]
                    ]

                    for r, gate_right in enumerate(gates[index + 1]):
                        if (
                            check_systems_conflicts(
                                flatten_list(systems_sets_left), systems_sets_right[r]
                            )
                            is False
                            and any(
                                min(systems_left) <= system_right <= max(systems_left)
                                for systems_left in systems_sets_left
                                for system_right in systems_sets_right[r]
                            )
                            is False
                        ):
                            gates[index].append(gate_right)
                            gates[index + 1].pop(r)
                            changing = True
                            if len(gates[index + 1]) == 0:
                                gates.pop(index + 1)
                            break

        for index, gate in enumerate(gates):
            if len(gate) > 1:
                gates[index] = GateInterleave(
                    *gate, merge=False, num_systems=self.num_systems
                )

        # TODO: Convert all GateInterleave to GateStack for performance?

        self.gates = flatten_list(gates)

    def decompactify(self):
        """Decompactify the circuit's gate sequence.

        This is achieved by expanding any gate compositions (i.e., :py:class:`~qhronology.quantum.gates.GateInterleave` and :py:class:`~qhronology.quantum.gates.GateStack` instances) into their constituent gate subsequences.

        Note that this transformation modifies the circuit's gate sequence (the :python:`gates` property) in-place.
        """
        gates = copy.deepcopy(self.gates)
        for index, gate in enumerate(gates):
            if type(gate) is GateStack:
                sequence = [element for element in gate.gates]
                boundaries = [-1] + gate.boundaries
                for n, gate in enumerate(sequence):
                    sequence[n]._targets = [
                        target + boundaries[n] + 1
                        for target in sequence[n].targets
                    ]
                    sequence[n]._controls = [
                        control + boundaries[n] + 1
                        for control in sequence[n].controls
                    ]
                    sequence[n]._anticontrols = [
                        anticontrol + boundaries[n] + 1
                        for anticontrol in sequence[n].anticontrols
                    ]
                gates[index] = sequence
            if type(gate) is GateInterleave:
                gates[index] = gate.gates
        self.gates = flatten_list(gates)

    def compile(
        self,
        return_string: bool | None = None,
        dtype: type[num] | object | None = None,
        expand: bool | None = None,
        headings: bool | None = None,
        align: bool | None = None,
    ) -> None | str:
        """Compile the quantum circuit to OpenQASM.

        Currently, OpenQASM (version 3) is the sole supported target language, though support for other languages may be implemented in future. In accordance with this standard, only numerical circuits with :math:`2`-dimensional (qubit) systems can be compiled, and no post-processing operations (i.e., traces and postselections) are supported. Additionally, measurements are always performed in the :math:`z`-basis, with each measured qubit being assigned a corresponding classical bit onto which its measurement results are conferred.

        By setting the :python:`return_string` argument to :python:`True`, the compiled OpenQASM program can be obtained as a multiline string, which can subsequently be written to a file in the standard way (or any variation thereof):

        .. raw:: latex

           \\begin{code}

        .. code:: python

           compiled = circuit.compiled(return_string=True)
           file = open("circuit.qasm", "w+")
           file.write(compiled)
           file.close()

        .. raw:: latex

           \\end{code}

        Arguments
        ---------
        return_string : bool
            Whether to return the compiled representation as a multiline string.
            If :python:`False`, the string is printed (not returned).
            Defaults to :python:`False`.
        dtype : type[num] | object
            The data type to which the circuit's constants (gate coefficients, exponents, and parameters) in the compiled representation are cast.
            If :python:`object`, conversion is not performed.
            Defaults to :python:`object`.
        expand : bool
            Whether to expand any fundamentally unpartite gates targeting multiple systems into equivalent sequences of single-system gates.
            Defaults to :python:`False`.
        headings : bool
            Whether to include section headings (as comments).
            Defaults to :python:`False`.
        align : bool
            Whether to include a column-alignment comment.
            Defaults to :python:`False`.

        Returns
        -------
        None
            Returned if :python:`return_string` is :python:`False`.
        str
            The circuit's OpenQASM representation. Returned if :python:`return_string` is :python:`True`.

        Note
        ----
        This method is currently experimental, and so non-conforming or otherwise invalid OpenQASM code may be assembled. Note also that not every gate provided by Qhronology has a corresponding definition in the OpenQASM language---those which cannot be compiled are:

        - :py:class:`~qhronology.quantum.gates.QuantumGate`
        - :py:class:`~qhronology.quantum.gates.GellMann`
        - :py:class:`~qhronology.quantum.gates.Diagonal`
        - (anti)controlled-:py:class:`~qhronology.quantum.gates.Measurement`

        in addition to :py:class:`~qhronology.quantum.gates.GateInterleave` or :py:class:`~qhronology.quantum.gates.GateStack` instances containing them.

        Note
        ----
        The input on each system must be in a non-superposition state in the computational basis, i.e., :math:`\\ket{0}` or :math:`\\ket{1}`. The corresponding input state is then replicated in the compilation via applying NOT gates to the appropriate systems of the default quantum register (initially in the state :math:`\\ket{0}^{\\otimes n}` for :math:`n` qubits).

        Note
        ----
        Although the compiler goes to great effort to produce conformant OpenQASM code, it is ultimately the responsibility of the user to ensure that all circuit customizations are compatible with the OpenQASM standard (and the intended target implementation or architecture). In particular, this includes the formats of all constants (i.e., coefficients, exponents, and parameters). In some cases, a circuit and its compiled representation may not correspond exactly, even if the OpenQASM code was assembled without error.
        """
        if self.dim != 2:
            raise ValueError("""Circuits with dimensionality not equal to 2 cannot be compiled.""")

        dtype = object if dtype is None else dtype
        expand = False if expand is None else expand
        headings = False if headings is None else headings
        align = False if align is None else align

        compiled = []
        circuit = copy.deepcopy(self)
        columns = []
        for index, gate in enumerate(circuit.gates):
            column = []
            if hasattr(gate, "_gates"):
                column = copy.deepcopy(gate.gates)
            else:
                column = [copy.deepcopy(gate)]

            structure = []
            for i, g in enumerate(column):
                if isinstance(g, Measurement):
                    for _ in g.targets:
                        structure.append([1])
                elif g.UNIPARTITE is True:
                    structure.append(1)
                else:
                    structure.append([1] if len(g.targets) == 0 else 1)

            if structure != []:
                if flatten_list(structure) != structure:
                    for s in structure:
                        columns.append(flatten_list([s]))
                else:
                    columns += [structure]

        circuit.decompactify()

        targets_measurements = list(set(flatten_list(
            [gate.targets for gate in circuit.gates if isinstance(gate, Measurement)]
        )))
        num_bits = len(targets_measurements)

        header = []
        header.append("OPENQASM 3.0;")
        header.append("""include "stdgates.inc";""")
        header.append("")

        if headings is True:
            header.append("// Registers")

        header.append(f"qubit[{circuit.num_systems}] q;")

        num_nots = 0
        if len(circuit.inputs) != 0:
            bitstring = encode(
                integer=decode(circuit.input()),
                num_systems=circuit.num_systems,
                return_type=str,
            )
            for index, bit in enumerate(bitstring):
                if bit == "1":
                    header.append(f"{Not.QASM} q[{index}];")
                    num_nots += 1

        if num_bits > 0:
            header.append(f"bit[{num_bits}] c;")

        header.append("")

        for gate in circuit.gates:
            if isinstance(gate, Measurement) is True:
                gate.controls = []
                gate.anticontrols = []
            gate_compiled = gate.compile(
                return_string=True,
                dtype=dtype,
                expand=expand,
            )
            compiled.append(gate_compiled)

        compiled = "\n".join(compiled)
        split = compiled.split("\n")
        definitions = []
        definition = []
        for index, line in enumerate(split):
            if "{" in line:
                definition.append(line)
                split[index] = None
            elif "}" in line:
                definition.append(line)
                definitions.append("\n".join(definition))
                definition = []
                split[index] = None
            elif len(definition) != 0:
                definition.append(line)
                split[index] = None

        definitions = list(dict.fromkeys(definitions))

        if len(definitions) != 0:
            definitions.append("")
            if headings is True:
                definitions.insert(0, "// Definitions")

        instructions = [line for line in split if line != None]
        for index, line in enumerate(instructions):
            if "measure" in line:
                bit = "".join([s for s in list(line) if s.isdigit()])
                instructions[index] = (
                    f"c[{targets_measurements.index(int(bit))}] = " + line
                )

        if headings is True and len(instructions) != 0:
            instructions.insert(0, "// Instructions")

        if align is True:
            columns = [
                [index + 1 if num_nots != 0 else index] * len(column)
                for index, column in enumerate(columns)
            ]
            columns = flatten_list(columns)
            header.insert(2, "// @columns " + f"{[0] * num_nots + columns}".replace(" ", ""))

        compiled = header + definitions + instructions
        compiled = "\n".join(compiled)
        if return_string is True:
            return compiled
        else:
            print(compiled)
