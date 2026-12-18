import dash_mantine_components as dmc

from components.common.tooltip import with_tooltip
from stko_utils.base import OptimizationMethod


def optimize_parameter_inputs(
    method: OptimizationMethod, values: dict, derived: dict
) -> list:
    """Inputs for an optimization method's parameters, filled with `values`
    (falling back to the defaults) and the values derived from the molecule.

    Switches have the id type ``mol-optimize-switch`` (read their
    ``checked``); every other input has ``mol-optimize-param`` (read its
    ``value``).
    """
    inputs = []
    for parameter in method.derived_parameters:
        value = derived.get(parameter.name)
        inputs.append(
            dmc.NumberInput(
                id={"type": "mol-optimize-param", "name": parameter.name},
                label=parameter.label,
                # description=parameter.description,
                value="" if value is None else value,
                min=parameter.min,
                max=parameter.max,
                step=parameter.step,
                allowDecimal=parameter.kind == "float",
                required=True,
            )
        )
    for parameter in method.parameters:
        value = values.get(parameter.name, parameter.default)
        if parameter.kind == "bool":
            # Wrapped like the other inputs to match labels
            inputs.append(
                dmc.InputWrapper(
                    dmc.Group(
                        dmc.Switch(
                            id={"type": "mol-optimize-switch", "name": parameter.name},
                            size="md",
                            withThumbIndicator=False,
                            checked=bool(value),
                            **{"aria-label": parameter.label},
                        ),
                        h="var(--input-height-sm)",
                    ),
                    label=parameter.label,
                    # description=parameter.description,
                )
            )
        elif parameter.kind == "select":
            inputs.append(
                dmc.Select(
                    id={"type": "mol-optimize-param", "name": parameter.name},
                    label=parameter.label,
                    # description=parameter.description,
                    data=[
                        {"value": option, "label": label}
                        for option, label in parameter.options
                    ],
                    value=value,
                    searchable=True,
                    clearable=False,
                    allowDeselect=False,
                    required=True,
                )
            )
        else:
            inputs.append(
                dmc.NumberInput(
                    id={"type": "mol-optimize-param", "name": parameter.name},
                    label=parameter.label,
                    # description=parameter.description,
                    value=value,
                    min=parameter.min,
                    max=parameter.max,
                    step=parameter.step,
                    allowDecimal=parameter.kind == "float",
                    required=True,
                )
            )
    return inputs


mol_optimize_modal = dmc.Modal(
    [
        dmc.Text(id="mol-optimize-description", mb="md", style={"display": "none"}),
        # Filled with the selected method's parameter inputs each time it opens
        dmc.SimpleGrid(
            id="mol-optimize-parameters",
            children=[],
            cols={"base": 1, "sm": 2},
            spacing="md",
            verticalSpacing="sm",
        ),
        dmc.Group(
            [
                dmc.Button(
                    "Reset to defaults",
                    id="mol-optimize-reset-button",
                    variant="default",
                    n_clicks=0,
                ),
                # Disabled while a parameter is not valid
                with_tooltip(
                    dmc.Button("Run", id="mol-optimize-run-button", n_clicks=0),
                    id="mol-optimize-run-tooltip",
                    label="",
                ),
            ],
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="mol-optimize-modal",
    title="Optimize",
    size="sm",
    opened=False,
    centered=True,
)
