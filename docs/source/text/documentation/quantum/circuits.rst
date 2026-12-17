.. include:: /styles.rst

.. _`sec:docs_circuits`:

********
Circuits
********

In Qhronology, quantum circuits are created as instances of the :py:class:`~qhronology.quantum.circuits.QuantumCircuit` class:

.. raw:: latex

   \begin{code}

.. code:: python

   from qhronology.quantum.circuits import QuantumCircuit

.. raw:: latex

   \end{code}

In the circuit diagram picturalism, time increases from left to right. Accordingly, the preparation of input states (given as instances of the :py:class:`~qhronology.quantum.states.QuantumState`) begins in the past (on the left), while post-processing (such as postselections and partial traces) occurs in the future (on the right). Intermediary operations on these states are represented by quantum gates, given as instances of the :py:class:`~qhronology.quantum.gates.QuantumGate` class and its derivatives. All of these events are connected by quantum wires, which represent the flow of quantum information (i.e., quantum probability amplitudes) through time.

Main class
==========

.. raw:: latex

   \enlargethispage{-2\baselineskip}

.. autoclass:: qhronology.quantum.circuits.QuantumCircuit
   :show-inheritance:

.. The below examples are not indented (using adjustwidth instead) because otherwise the \tcblowerspaced gets extra spacing above it.

.. raw:: latex

   \begin{adjustwidth}{2.5em}{0cm}

.. rubric:: :styleheader6:`Examples`

.. raw:: latex

   \enlargethispage{\baselineskip}

.. raw:: latex

   \begin{codetitled}{Quantum bit-flip}{}

.. literalinclude:: /text/examples/docstrings/circuit_bitflip.py
   :language: python
   :caption: Quantum bit-flip

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> bitflip.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_bitflip.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_bitflip-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_bitflip-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> input_state.print()
   |ψ⟩ = a|0⟩ + b|1⟩
   >>> output_state.print()
   |ψ′⟩ = b|0⟩ + a|1⟩

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \begin{codetitled}{Arbitrary state generation}{}

.. literalinclude:: /text/examples/docstrings/circuit_arbitrary.py
   :language: python
   :caption: Arbitrary state generation

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> generator.diagram(force_separation=True)

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_arbitrary.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_arbitrary-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_arbitrary-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> arbitrary_state.print()
   |ψ⟩ = cos(θ)|0⟩ + exp(I*φ)*sin(θ)|1⟩

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \enlargethispage{\baselineskip}

.. raw:: latex

   \begin{codetitled}{Unitarity of general symbolic gates}{}

.. literalinclude:: /text/examples/docstrings/circuit_unitarity.py
   :language: python
   :caption: Unitarity of general symbolic gates

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> unitarity.diagram(visible={"gates"})

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_unitarity.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_unitarity-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_unitarity-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> U
   Matrix([
   [U[0, 0], U[0, 1]],
   [U[1, 0], U[1, 1]]])
   >>> Ud
   Matrix([
   [conjugate(U[0, 0]), conjugate(U[1, 0])],
   [conjugate(U[0, 1]), conjugate(U[1, 1])]])
   >>> unitarity.gate(simplification=True)
   Matrix([
   [1, 0],
   [0, 1]])

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \vspace*{0.35\baselineskip}

.. raw:: latex

   \enlargethispage{\baselineskip}

.. raw:: latex

   \begin{codetitled}{CNOTs equivalent to SWAP}{}

.. literalinclude:: /text/examples/docstrings/circuit_swapcnots.py
   :language: python
   :caption: CNOTs equivalent to SWAP

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> swapcnots.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_swapcnots.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_swapcnots-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_swapcnots-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> swapcnots.gate()
   Matrix([
   [1, 0, 0, 0],
   [0, 0, 1, 0],
   [0, 1, 0, 0],
   [0, 0, 0, 1]])
   >>> input_upper.print()
   |ψ⟩ = a|0⟩ + b|1⟩
   >>> input_lower.print()
   |φ⟩ = c|0⟩ + d|1⟩
   >>> swapcnots.input().print()
   |ψ⊗φ⟩ = a*c|0,0⟩ + a*d|0,1⟩ + b*c|1,0⟩ + b*d|1,1⟩
   >>> output_upper.print()
   |ψ′⟩⟨ψ′| = c*conjugate(c)|0⟩⟨0| + c*conjugate(d)|0⟩⟨1| + d*conjugate(c)|1⟩⟨0| + d*conjugate(d)|1⟩⟨1|
   >>> output_lower.print()
   |φ′⟩⟨φ′| = a*conjugate(a)|0⟩⟨0| + a*conjugate(b)|0⟩⟨1| + b*conjugate(a)|1⟩⟨0| + b*conjugate(b)|1⟩⟨1|
   >>> output_total.print()
   |(ψ⊗φ)′⟩ = a*c|0,0⟩ + b*c|0,1⟩ + a*d|1,0⟩ + b*d|1,1⟩
   >>> output_upper.distance(input_lower)
   0
   >>> output_lower.distance(input_upper)
   0
   >>> output_upper.fidelity(input_lower)
   1
   >>> output_lower.fidelity(input_upper)
   1

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \vspace*{0.35\baselineskip}

.. raw:: latex

   \enlargethispage{\baselineskip}

.. raw:: latex

   \begin{codetitled}{Bell postselection}{}

.. literalinclude:: /text/examples/docstrings/circuit_postselection.py
   :language: python
   :caption: Bell postselection

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> postselection.diagram(sep=(4, 1))

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_postselection.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_postselection-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_postselection-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> input_state.print()
   |ψ⟩ = a|0⟩ + b|1⟩
   >>> output_state.print()
   |ψ′⟩ = a|0⟩ + b|1⟩

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \end{adjustwidth}

.. raw:: latex

   \hrulefillthick

.. _`sec:docs_circuits_properties`:

Constructor argument properties
-------------------------------

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.inputs

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.gates

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.traces

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.postselections

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.numerical

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \enlargethispage{0.5\baselineskip}

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.array

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.dtype

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \enlargethispage{\baselineskip}

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.symbols

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.substitutions

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.simplification

.. raw:: latex

   \hrulefillthick

Read-only properties
--------------------

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.dim

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.systems

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.systems_traces

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.systems_postselections

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.systems_removed

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.num_systems

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.num_systems_inputs

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.num_systems_gates

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.num_systems_gross

.. raw:: latex

   \newpage
   \null
   \vspace*{-2.35\baselineskip}

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.num_systems_net

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.num_systems_removed

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.input_is_vector

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.gate_is_linear

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.post_is_vector

.. raw:: latex

   \hrulefillthick

.. autoproperty:: qhronology.quantum.circuits.QuantumCircuit.output_is_vector

.. raw:: latex

   \hrulefillthick

.. _`sec:docs_circuits_overloadings`:

Operator overloadings
---------------------

Note that the infix operators corresponding to each of the following methods are also supported.

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.eq

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.ne

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.contains

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.getitem

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.and_

.. The below examples are not indented (using adjustwidth instead) because otherwise the \tcblowerspaced gets extra spacing above it.

.. raw:: latex

   \begin{adjustwidth}{2.5em}{0cm}

.. rubric:: :styleheader6:`Examples`

.. raw:: latex

   \begin{codetitled}{Tensor composition of GHZ state and W state generators}{}

.. literalinclude:: /text/examples/docstrings/circuit_composition_tensor_generators.py
   :language: python
   :caption: Tensor composition of GHZ state and W state generators

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> generator_ghz.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_tensor_generators_generator_ghz.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_generators_generator_ghz-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_generators_generator_ghz-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> generator_w.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_tensor_generators_generator_w.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_generators_generator_w-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_generators_generator_w-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> generators.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_tensor_generators_generators.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_generators_generators-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_generators_generators-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> ghz_state.print()
   ρ_GHZ = 1/2|0,0,0⟩⟨0,0,0| + 1/2|0,0,0⟩⟨1,1,1| + 1/2|1,1,1⟩⟨0,0,0| + 1/2|1,1,1⟩⟨1,1,1|
   >>> w_state.print()
   ρ_W = 1/3|0,0,1⟩⟨0,0,1| + 1/3|0,0,1⟩⟨0,1,0| + 1/3|0,0,1⟩⟨1,0,0| + 1/3|0,1,0⟩⟨0,0,1| + 1/3|0,1,0⟩⟨0,1,0| + 1/3|0,1,0⟩⟨1,0,0| + 1/3|1,0,0⟩⟨0,0,1| + 1/3|1,0,0⟩⟨0,1,0| + 1/3|1,0,0⟩⟨1,0,0|

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \begin{codetitled}{Tensor composition of quantum teleportation and Bell preselection}{}

.. literalinclude:: /text/examples/docstrings/circuit_composition_tensor_teleportation.py
   :language: python
   :caption: Tensor composition of quantum teleportation and Bell preselection

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> teleporter.diagram(sep=(2, 1), force_separation=True)

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_tensor_teleportation_teleporter.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_teleportation_teleporter-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_teleportation_teleporter-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> bell_preselection.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_tensor_teleportation_bell_preselection.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_teleportation_bell_preselection-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_teleportation_bell_preselection-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> teleporter_postselected.diagram(sep=(2, 1), force_separation=True)

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_tensor_teleportation_teleporter_postselected.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_teleportation_teleporter_postselected-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_tensor_teleportation_teleporter_postselected-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> teleporting_state.print()
   |ψ⟩ = a|0⟩ + b|1⟩
   >>> teleported_state.print()
   ρ = a*conjugate(a)|0⟩⟨0| + a*conjugate(b)|0⟩⟨1| + b*conjugate(a)|1⟩⟨0| + b*conjugate(b)|1⟩⟨1|

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \end{adjustwidth}

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.mul

.. The below examples are not indented (using adjustwidth instead) because otherwise the \tcblowerspaced gets extra spacing above it.

.. raw:: latex

   \begin{adjustwidth}{2.5em}{0cm}

.. rubric:: :styleheader6:`Examples`

.. raw:: latex

   \begin{codetitled}{Multiplication composition of GHZ state and W state generators}{}

.. literalinclude:: /text/examples/docstrings/circuit_composition_multiplication_generators.py
   :language: python
   :caption: Multiplication composition of GHZ state and W state generators

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> generator_ghz.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_multiplication_generators_generator_ghz.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_generators_generator_ghz-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_generators_generator_ghz-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> generator_w.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_multiplication_generators_generator_w.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_generators_generator_w-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_generators_generator_w-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> generators.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_multiplication_generators_generators.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_generators_generators-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_generators_generators-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> output_state.print()
   |ψ⟩ = -sqrt(3)/6|0,0,0⟩ + sqrt(6)/6|0,0,1⟩ + sqrt(6)/6|0,1,0⟩ + sqrt(3)/6|0,1,1⟩ + sqrt(6)/6|1,0,0⟩ + -sqrt(3)/3|1,1,0⟩

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \begin{codetitled}{Multiplication composition of quantum teleportation and Bell preselection}{}

.. literalinclude:: /text/examples/docstrings/circuit_composition_multiplication_teleportation.py
   :language: python
   :caption: Multiplication composition of quantum teleportation and Bell preselection

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> input_states.diagram(sep=(5, 1))

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_multiplication_teleportation_input_states.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_input_states-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_input_states-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> bell_preparation.diagram(sep=(2, 1), force_separation=True, visible={"gates"})

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_multiplication_teleportation_bell_preparation.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_bell_preparation-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_bell_preparation-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> entanglement.diagram(sep=(2, 1), force_separation=True, visible={"gates"})

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_multiplication_teleportation_entanglement.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_entanglement-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_entanglement-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> measurements.diagram(sep=(2, 1), force_separation=True, visible={"gates", "outputs"})

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_multiplication_teleportation_measurements.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_measurements-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_measurements-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> teleporter_postselected.diagram(sep=(2, 1), force_separation=True)

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_composition_multiplication_teleportation_teleporter_postselected.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_teleporter_postselected-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_composition_multiplication_teleportation_teleporter_postselected-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> teleporting_state.print()
   |ψ⟩ = a|0⟩ + b|1⟩
   >>> teleported_state.print()
   ρ = a*conjugate(a)|0⟩⟨0| + a*conjugate(b)|0⟩⟨1| + b*conjugate(a)|1⟩⟨0| + b*conjugate(b)|1⟩⟨1|

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \end{adjustwidth}

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.matmul

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.or_

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.xor_

.. raw:: latex

   \hrulefillthick

.. _`sec:docs_circuits_methods`:

Methods
-------

.. raw:: latex

   \enlargethispage{\baselineskip}

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.input

.. raw:: latex

   \newpage
   \null
   \vspace*{-2.25\baselineskip}

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \enlargethispage{\baselineskip}

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.gate

.. raw:: latex

   \hrulefillthick

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.matrix

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \enlargethispage{-2\baselineskip}

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.output

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \enlargethispage{-\baselineskip}

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.state

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \newpage

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.measure

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \enlargethispage{\baselineskip}

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.diagram

   .. raw:: latex

      \begin{adjustwidth}{0.00cm}{0cm}

   .. rubric:: :styleheader6:`Examples`

   .. raw:: latex

      \begin{code}

   .. literalinclude:: /text/examples/docstrings/diagram_circuit.py
      :language: python

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \vspace*{0.15\baselineskip}

   .. raw:: latex

      \enlargethispage{\baselineskip}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 0), sep=(1, 1), style="unicode")

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_unicode.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_unicode-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_unicode-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 0), sep=(1, 1), style="unicode_alt")

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_shaded.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_shaded-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_shaded-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 0), sep=(1, 1), style="ascii")

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_ascii.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_ascii-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_ascii-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 0), sep=(1, 1), force_separation=True)

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_forceseparation.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_forceseparation-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_forceseparation-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 0), sep=(1, 1), uniform_spacing=True)

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_uniformspacing.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_uniformspacing-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_uniformspacing-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 0), sep=(2, 1), force_separation=True)

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_separation_horizontal_increase.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_separation_horizontal_increase-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_separation_horizontal_increase-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \newpage

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 0), sep=(0, 1), force_separation=True)

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_separation_horizontal_decrease.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_separation_horizontal_decrease-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_separation_horizontal_decrease-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 0), sep=(1, 2), force_separation=True)

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_separation_vertical_increase.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_separation_vertical_increase-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_separation_vertical_increase-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(1, 0), sep=(1, 1), force_separation=True)

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_padding_horizontal_increase.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_padding_horizontal_increase-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_padding_horizontal_increase-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \begin{code}

   .. code:: python

      >>> circuit.diagram(pad=(0, 1), sep=(1, 1), force_separation=True)

   .. raw:: latex

      \includegraphics[scale=1.25, trim=-0.02cm -0.12cm 0 0.00cm]{text_examples_docstrings_diagram_circuit_padding_vertical_increase.pdf}
      \vspace{-1\baselineskip}

   ..

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_padding_vertical_increase-dark.png
            :scale: 36 %
            :align: left
            :class: only-dark

      .. only:: html

         .. image:: /figures/output/text_examples_docstrings_diagram_circuit_padding_vertical_increase-light.png
            :scale: 36 %
            :align: left
            :class: only-light

   .. raw:: latex

      \end{code}

   .. raw:: latex

      \end{adjustwidth}

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \newpage

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.compactify

.. The below examples are not indented (using adjustwidth instead) because otherwise the \tcblowerspaced gets extra spacing above it.

.. raw:: latex

   \begin{adjustwidth}{2.5em}{0cm}

.. rubric:: :styleheader6:`Examples`

.. raw:: latex

   \enlargethispage{-5\baselineskip}

.. raw:: latex

   \begin{codetitled}{Compactification of SWAP gates}{}

.. literalinclude:: /text/examples/docstrings/circuit_compactify_swaps.py
   :language: python
   :caption: Compactification of SWAP gates

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> circuit.diagram(sep=(2, 1), force_separation=True, visible={"gates"})

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_compactify_swaps.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compactify_swaps-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compactify_swaps-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> circuit.compactify()
   >>> circuit.diagram(sep=(2, 1), force_separation=True, visible={"gates"})

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_compactify_swaps_compactified.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compactify_swaps_compactified-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compactify_swaps_compactified-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \vspace*{0.5\baselineskip}

.. raw:: latex

   \enlargethispage{-\baselineskip}

.. raw:: latex

   \begin{codetitled}{Compactification of Toffoli gate decomposition}{}

.. literalinclude:: /text/examples/docstrings/circuit_compactify_toffoli.py
   :language: python
   :caption: Compactification of Toffoli gate decomposition

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> circuit.diagram(sep=(1, 2), force_separation=True, visible={"gates"})

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_compactify_toffoli.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compactify_toffoli-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compactify_toffoli-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> circuit.compactify()
   >>> circuit.diagram(sep=(1, 2), force_separation=True, visible={"gates"})

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_compactify_toffoli_compactified.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compactify_toffoli_compactified-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compactify_toffoli_compactified-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \end{adjustwidth}

.. raw:: latex

   \vspace{0.5\baselineskip}

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \enlargethispage{\baselineskip}

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.decompactify

.. The below examples are not indented (using adjustwidth instead) because otherwise the \tcblowerspaced gets extra spacing above it.

.. raw:: latex

   \begin{adjustwidth}{2.5em}{0cm}

.. rubric:: :styleheader6:`Examples`

.. raw:: latex

   \begin{codetitled}{Decompactification of a quantum walk circuit}{}

.. literalinclude:: /text/examples/docstrings/circuit_decompactify_walk.py
   :language: python
   :caption: Decompactification of a quantum walk circuit

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> circuit.diagram(sep=(0, 2), uniform_spacing=True)

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_decompactify_walk.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_decompactify_walk-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_decompactify_walk-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> circuit.decompactify()
   >>> circuit.diagram(sep=(0, 2), uniform_spacing=True)

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_decompactify_walk_decompactified.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_decompactify_walk_decompactified-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_decompactify_walk_decompactified-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \begin{codetitled}{Decompactification of a random circuit (approximating chaotic output)}{}

.. literalinclude:: /text/examples/docstrings/circuit_decompactify_chaotic.py
   :language: python
   :caption: Decompactification of a random circuit (approximating chaotic output)

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> circuit.diagram(sep=(1, 2), force_separation=True)

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_decompactify_chaotic.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_decompactify_chaotic-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_decompactify_chaotic-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> circuit.decompactify()
   >>> circuit.diagram(sep=(0, 2), force_separation=True)

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_decompactify_chaotic_decompactified.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_decompactify_chaotic_decompactified-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_decompactify_chaotic_decompactified-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \end{adjustwidth}

.. raw:: latex

   \vspace{0.5\baselineskip}

.. raw:: latex

   \hrulefillthick

.. raw:: latex

   \newpage

.. automethod:: qhronology.quantum.circuits.QuantumCircuit.compile

.. The below examples are not indented (using adjustwidth instead) because otherwise the \tcblowerspaced gets extra spacing above it.

.. raw:: latex

   \begin{adjustwidth}{2.5em}{0cm}

.. raw:: latex

   \enlargethispage{-2\baselineskip}

.. rubric:: :styleheader6:`Examples`

.. raw:: latex

   \begin{codetitled}{Compilation of W state generation}{}

.. literalinclude:: /text/examples/docstrings/circuit_compile_w.py
   :language: python
   :caption: Compilation of W state generation

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> circuit.diagram()

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_compile_w.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compile_w-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compile_w-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> circuit.compile(dtype=np.float32, headings=True)
   OPENQASM 3.0;
   include "stdgates.inc";

   // Registers
   qubit[3] q;

   // Instructions
   ry(1.9106332) q[0];
   ctrl @ h q[0], q[1];
   ctrl @ x q[1], q[2];
   ctrl @ x q[0], q[1];
   x q[0];

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \newpage

.. raw:: latex

   \enlargethispage{-\baselineskip}

.. raw:: latex

   \begin{codetitled}{Compilation of a Fourier transform adder}{}

.. literalinclude:: /text/examples/docstrings/circuit_compile_adder_fourier.py
   :language: python
   :caption: Compilation of a Fourier transform adder

.. raw:: latex

   \tcblowerspaced

.. code:: python

   >>> circuit.diagram(sep=(0, 1))

.. raw:: latex

   \includegraphics[scale=1.25, trim=-0.02cm 0.00cm 0 -0.10cm]{text_examples_docstrings_circuit_compile_adder_fourier.pdf}
   \vspace{-1\baselineskip}

..

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compile_adder_fourier-dark.png
         :scale: 36 %
         :align: left
         :class: only-dark

   .. only:: html

      .. image:: /figures/output/text_examples_docstrings_circuit_compile_adder_fourier-light.png
         :scale: 36 %
         :align: left
         :class: only-light

.. code:: python

   >>> circuit.compile(dtype=float, headings=True, align=True)
   OPENQASM 3.0;
   include "stdgates.inc";
   // @columns [0,0,0,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16]

   // Registers
   qubit[8] q;
   x q[1];
   x q[3];
   x q[5];
   x q[7];
   bit[4] c;

   // Definitions
   gate ffff q_0, q_1, q_2, q_3 {
     h q_0;
     ctrl @ pow(0.5) @ z q_1, q_0;
     ctrl @ pow(0.25) @ z q_2, q_0;
     ctrl @ pow(0.125) @ z q_3, q_0;
     h q_1;
     ctrl @ pow(0.5) @ z q_2, q_1;
     ctrl @ pow(0.25) @ z q_3, q_1;
     h q_2;
     ctrl @ pow(0.5) @ z q_3, q_2;
     h q_3;
   }

   // Instructions
   ffff q[4], q[5], q[6], q[7];
   ctrl @ z q[0], q[4];
   ctrl @ pow(0.5) @ z q[1], q[4];
   ctrl @ pow(0.25) @ z q[2], q[4];
   ctrl @ pow(0.125) @ z q[3], q[4];
   ctrl @ z q[1], q[5];
   ctrl @ pow(0.5) @ z q[2], q[5];
   ctrl @ pow(0.25) @ z q[3], q[5];
   ctrl @ z q[2], q[6];
   ctrl @ pow(0.5) @ z q[3], q[6];
   ctrl @ z q[3], q[7];
   inv @ ffff q[4], q[5], q[6], q[7];
   c[0] = measure q[4];
   c[1] = measure q[5];
   c[2] = measure q[6];
   c[3] = measure q[7];

.. raw:: latex

   \end{codetitled}

.. raw:: latex

   \end{adjustwidth}