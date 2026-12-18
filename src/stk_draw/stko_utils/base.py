"""
Optimization Method
===================


What stk-draw knows about one optimization method: its parameters, their
default values, and how to make its optimizer. Each method is defined in
its own module in this package and collected in ``registry.py``.

There are two kinds of method:

* ``"build"`` methods are stk optimizers that only work while the
  molecule is being constructed (they need the building block of each
  atom to find the long bonds between building blocks). Running one
  rebuilds the molecule from the topology graph and building blocks.
* ``"molecule"`` methods are stko optimizers that take the built molecule
  as it is and return it with new positions.
"""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
import logging
import threading
from typing import Any, Literal

import stk

from utils.text import join_words


ParameterKind = Literal["float", "int", "bool", "select"]
Stage = Literal["build", "molecule"]

RANDOM_SEED_MAX = 2**31 - 1


@dataclass(frozen=True)
class Parameter:
    """A value the user can set for an optimization method."""

    name: str
    label: str
    kind: ParameterKind
    default: Any
    description: str = ""
    min: float | None = None
    max: float | None = None
    step: float | None = None
    # For "select" parameters: (value, label) pairs
    options: tuple[tuple[str, str], ...] = ()

    @property
    def noun(self) -> str:
        """The label for use in a sentence: lowercase, without its units
        (e.g., ``"max step"`` for ``"Max step (Å)"``)."""
        return self.label.split(" (")[0].lower()

    def problem(self, value: Any) -> tuple[str, str] | None:
        """
        What to do to make `value` valid, as (verb, object), e.g.
        ``("enter", "max steps")``, or None if it is valid.
        """
        if self.kind == "bool":
            return None
        if self.kind == "select":
            if value not in {option for option, _ in self.options}:
                return "select", self.noun
            return None
        if value is None or value == "":
            return "enter", self.noun
        try:
            number = int(value) if self.kind == "int" else float(value)
        except (TypeError, ValueError):
            return "enter", f"a number for {self.noun}"
        if self.min is not None and number < self.min:
            return "enter", f"{self.noun} of at least {self.min:g}"
        if self.max is not None and number > self.max:
            return "enter", f"{self.noun} of at most {self.max:g}"
        return None

    def clean(self, value: Any) -> Any:
        """
        Convert a value from the parameters form to this parameter's type.

        Raises:
            ValueError: If the value is missing, the wrong type, out of
                range, or not one of the options.
        """
        problem = self.problem(value)
        if problem:
            verb, obj = problem
            raise ValueError(f"{verb.capitalize()} {obj}")
        if self.kind == "bool":
            return bool(value)
        if self.kind == "select":
            return value
        return int(value) if self.kind == "int" else float(value)


@dataclass(frozen=True)
class DerivedParameter:
    """
    A value set from the molecule each time the form opens (or is reset),
    which the user can then change. Not saved between runs, since it
    belongs to the molecule.
    """

    name: str
    label: str
    description: str
    compute: Callable[[stk.Molecule], Any]
    kind: ParameterKind = "int"
    min: float | None = None
    max: float | None = None
    step: float | None = None

    def parameter(self, default: Any = None) -> Parameter:
        """This value as a form parameter, defaulting to `default`."""
        return Parameter(
            self.name, self.label, self.kind, default, self.description,
            min=self.min, max=self.max, step=self.step,
        )


@dataclass(frozen=True)
class OptimizationMethod:
    """An optimization method offered in the molecule card.

    Attributes:
        key: Id used in the menu, stores and saved parameters.
        label: Display name (e.g., ``"GFN-FF"``).
        description: Shown at the top of the optimize modal.
        stage: ``"build"`` or ``"molecule"`` (see the module docstring).
        parameters: The values the user can set.
        make_optimizer: cleaned parameters (derived ones included) -> stk
            or stko optimizer.
        derived_parameters: Values set from the molecule, which the user
            can change.
        noun: Name for use in a sentence (e.g., ``"metal optimizer"`` in
            "Run metal optimizer"). Defaults to the label, for names and
            acronyms that keep their capitals.
    """

    key: str
    label: str
    description: str
    stage: Stage
    parameters: tuple[Parameter, ...]
    make_optimizer: Callable[[dict], Any]
    derived_parameters: tuple[DerivedParameter, ...] = ()
    noun: str = ""

    def __post_init__(self):
        if not self.noun:
            object.__setattr__(self, "noun", self.label)

    @property
    def form_parameters(self) -> tuple[Parameter, ...]:
        """Every value in the form: the derived ones (which have no
        default) first, then the parameters."""
        return (
            *(derived.parameter() for derived in self.derived_parameters),
            *self.parameters,
        )

    def defaults(self) -> dict:
        return {parameter.name: parameter.default for parameter in self.parameters}

    def clean(self, values: dict) -> dict:
        """
        Check the values from the parameters form, filling in defaults for
        any that are missing.

        Raises:
            ValueError: If a value is not valid, or a derived value is
                missing.
        """
        return {
            parameter.name: parameter.clean(values.get(parameter.name, parameter.default))
            for parameter in self.form_parameters
        }

    def without_derived(self, values: dict) -> dict:
        """`values` without the derived ones, which belong to the molecule
        and so are not saved between runs."""
        names = {derived.name for derived in self.derived_parameters}
        return {name: value for name, value in values.items() if name not in names}

    def instruction(self, values: dict, goal: str) -> str | None:
        """
        What to do to make the form values valid, worded like the app's
        tooltips (e.g., ``"Select solvent and enter max force and max steps
        to optimize"`` for the goal ``"optimize"``), or None if they are.
        """
        objects_by_verb = {}
        for parameter in self.form_parameters:
            problem = parameter.problem(values.get(parameter.name, parameter.default))
            if problem:
                verb, obj = problem
                objects_by_verb.setdefault(verb, []).append(obj)
        if not objects_by_verb:
            return None
        text = " and ".join(
            f"{verb} {join_words(objects)}" for verb, objects in objects_by_verb.items()
        )
        return f"{text[0].upper()}{text[1:]} to {goal}"

    def derive(self, mol: stk.Molecule | None) -> dict:
        if mol is None:
            return {}
        return {
            derived.name: derived.compute(mol) for derived in self.derived_parameters
        }

    def optimizer(self, values: dict):
        """
        Make the optimizer for the given form values.

        Raises:
            ValueError: If a value is not valid.
        """
        return self.make_optimizer(self.clean(values))


@contextmanager
def captured_warnings() -> Iterator[list[str]]:
    """
    Collect the warnings stk and stko log in this thread while optimizing,
    such as GFN-FF not converging, which does not raise an error.
    """
    messages = []
    thread = threading.get_ident()

    class Handler(logging.Handler):
        def emit(self, record):
            if record.thread == thread:
                messages.append(record.getMessage())

    handler = Handler(logging.WARNING)
    loggers = [logging.getLogger(name) for name in ("stk", "stko")]
    for logger in loggers:
        logger.addHandler(handler)
    try:
        yield messages
    finally:
        for logger in loggers:
            logger.removeHandler(handler)
