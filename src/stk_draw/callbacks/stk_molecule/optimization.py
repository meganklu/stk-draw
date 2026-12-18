"""
stk Molecule Optimization Callbacks
===================================


Callbacks for optimizing the stk molecule with the methods in
``stko_utils/registry.py``.

Choosing a method in the Optimize menu opens a modal with its parameters.
Running it shows a loading notification and puts the request in the
``mol-optimizer`` store, which starts the optimization in a separate
callback (``optimize_mol``), so the notification shows before the
optimization starts. Build methods rebuild the molecule with their stk
optimizer; the others run on the built molecule.

``optimize_mol`` puts the result in ``mol-optimize-result``, tagged with the request's
notification id. ``assets/optimization.js`` applies it (molecule and
finished notification) and clears the request, but only if the request is
still current. Running a new optimization, or rebuilding the molecule,
cancels the current one: its notification shows it was canceled at once.
It is not stopped on the server, so it runs to the end and its result is
dropped.
"""

from dash import (
    ALL,
    callback,
    clientside_callback,
    ClientsideFunction,
    ctx,
    Input,
    Output,
    State,
    no_update,
)
from dash.exceptions import PreventUpdate
from stk_utils.stk_dict import mol_to_dict, mol_from_dict
from stk_utils.build import build
from stko_utils.base import OptimizationMethod, captured_warnings
from stko_utils.registry import OPTIMIZATION_METHODS
from components.common.notification import finish_loading, loading
from components.stk_molecule.modals import optimize_parameter_inputs


def requested_method(request: dict | None) -> OptimizationMethod | None:
    """The method of a ``mol-optimizer`` request, or None if there is none."""
    if not request:
        return None
    return OPTIMIZATION_METHODS.get(request.get("method"))


def optimization_finished(
    request: dict, method: OptimizationMethod, warnings: list[str]
):
    """Finish the request's loading notification after a successful run.
    Warnings (e.g., GFN-FF not converging) turn it into a warning."""
    if warnings:
        return finish_loading(
            request["notification"],
            f"Molecule optimized with {method.noun} with warnings:\n"
            + "\n".join(warnings),
            "warning",
        )
    return finish_loading(
        request["notification"], f"Molecule optimized with {method.noun}"
    )


def optimization_failed(request: dict, method: OptimizationMethod, error):
    """Finish the request's loading notification after a failed run."""
    if isinstance(error, ValueError):
        message = str(error)
    else:
        message = f"{type(error).__name__}: {error}"
    return finish_loading(
        request["notification"], f"{method.label} failed: {message}", "danger"
    )


def optimization_canceled(request: dict, reason: str = ""):
    """Finish the request's loading notification when it is canceled."""
    method = requested_method(request)
    label = method.label if method else "Optimization"
    message = f"{label} canceled"
    if reason:
        message += f": {reason}"
    return finish_loading(request["notification"], message, "danger")


def optimization_result(request: dict, notifications, mol=None) -> dict:
    """A ``mol-optimize-result`` for the request (no `mol` on failure)."""
    result = {"id": request["notification"]["id"], "notifications": notifications}
    if mol is not None:
        result["mol"] = mol_to_dict(mol)
    return result


def derived_values(method: OptimizationMethod, mol_data: dict | None) -> dict:
    if not mol_data or not method.derived_parameters:
        return {}
    return method.derive(mol_from_dict(mol_data))


@callback(
    Output("mol-optimize-dropdown", "disabled"),
    Output("mol-optimize-dropdown-button", "disabled"),
    Input("mol", "data")
)
def enable_optimize(mol_data):
    if mol_data:
        return False, False
    return True, True


@callback(
    Output("mol-optimize-tooltip", "disabled"),
    Input("mol-optimize-dropdown", "disabled"),
)
def enable_optimize_tooltip(disabled):
    return not disabled


@callback(
    Output("mol-optimize-modal", "opened", allow_duplicate=True),
    Output("mol-optimize-modal", "title"),
    Output("mol-optimize-description", "children"),
    Output("mol-optimize-parameters", "children", allow_duplicate=True),
    Output("mol-optimize-method", "data"),
    Input({"type": "mol-optimize-method-button", "method": ALL}, "n_clicks"),
    State("mol", "data"),
    State("mol-optimize-params", "data"),
    prevent_initial_call=True,
)
def open_optimize_modal(n_clicks, mol_data, saved_params):
    if not ctx.triggered_id or not ctx.triggered[0]["value"]:
        raise PreventUpdate
    method = OPTIMIZATION_METHODS[ctx.triggered_id["method"]]
    values = (saved_params or {}).get(method.key, {})
    return (
        True,
        f"Run {method.noun}",
        method.description,
        optimize_parameter_inputs(method, values, derived_values(method, mol_data)),
        method.key,
    )


@callback(
    Output("mol-optimize-parameters", "children", allow_duplicate=True),
    Input("mol-optimize-reset-button", "n_clicks"),
    State("mol-optimize-method", "data"),
    State("mol", "data"),
    prevent_initial_call=True,
)
def reset_optimize_parameters(n_clicks, method_key, mol_data):
    method = OPTIMIZATION_METHODS.get(method_key)
    if not n_clicks or method is None:
        raise PreventUpdate
    return optimize_parameter_inputs(
        method, method.defaults(), derived_values(method, mol_data)
    )


@callback(
    Output("mol-optimize-run-button", "disabled"),
    Output("mol-optimize-run-tooltip", "label"),
    Input({"type": "mol-optimize-param", "name": ALL}, "value"),
    State("mol-optimize-method", "data"),
)
def enable_optimize_run(values, method_key):
    method = OPTIMIZATION_METHODS.get(method_key)
    if method is None:
        return True, no_update
    form = {state["id"]["name"]: state.get("value") for state in ctx.inputs_list[0]}
    instruction = method.instruction(form, "optimize")
    if instruction:
        return True, instruction
    return False, no_update


@callback(
    Output("mol-optimize-run-tooltip", "disabled"),
    Input("mol-optimize-run-button", "disabled"),
)
def enable_optimize_run_tooltip(disabled):
    return not disabled


@callback(
    Output("mol-optimize-modal", "opened", allow_duplicate=True),
    Output("mol-optimize-params", "data"),
    Output("mol-optimizer", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("mol-optimize-run-button", "n_clicks"),
    State("mol-optimize-method", "data"),
    State({"type": "mol-optimize-param", "name": ALL}, "value"),
    State({"type": "mol-optimize-switch", "name": ALL}, "checked"),
    State("mol-optimize-params", "data"),
    State("mol-optimizer", "data"),
    prevent_initial_call=True,
)
def run_optimization(n_clicks, method_key, values, checked, saved_params, running):
    method = OPTIMIZATION_METHODS.get(method_key)
    if not n_clicks or method is None:
        raise PreventUpdate

    form = {
        state["id"]["name"]: state.get("value")
        for states in ctx.states_list[1:3]
        for state in states
    }
    try:
        params = method.clean(form)
    except ValueError:
        raise PreventUpdate  # Run is disabled until the parameters are valid

    notifications, notification = loading(
        f"Optimizing molecule with {method.noun}"
    )
    if running:
        # Replacing the request cancels the running optimization
        notifications = (
            optimization_canceled(running, f"{method.noun} started") + notifications
        )
    request = {"method": method.key, "params": params, "notification": notification}
    return (
        False,
        {**(saved_params or {}), method.key: method.without_derived(params)},
        request,
        notifications,
    )


@callback(
    Output("mol-optimize-result", "data"),
    Input("mol-optimizer", "data"),
    State("mol", "data"),
    State("graph", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def optimize_mol(request, mol_data, graph_data, bb_data):
    method = requested_method(request)
    if method is None:
        raise PreventUpdate  # the request was cleared
    try:
        with captured_warnings() as warnings:
            if method.stage == "build":
                # Rebuild the molecule with the method's stk optimizer
                mol = build(graph_data, bb_data, method.optimizer(request["params"]))
            else:
                mol = mol_from_dict(mol_data)
                mol = method.optimizer(request["params"]).optimize(mol)
    except Exception as e:
        # Keep the molecule as it was
        return optimization_result(request, optimization_failed(request, method, e))
    return optimization_result(
        request, optimization_finished(request, method, warnings), mol
    )


clientside_callback(
    ClientsideFunction(namespace="optimization", function_name="apply_result"),
    Output("mol", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("mol-optimizer", "data", allow_duplicate=True),
    Input("mol-optimize-result", "data"),
    State("mol-optimizer", "data"),
    prevent_initial_call=True,
)
