"""
Radius Callbacks
================


Callbacks for the tube and sphere radius buttons of a view's appearance menu,
registered once per view by :func:`radius_callbacks`.
"""

from dash import callback, ctx, Input, Output, State, no_update


def radius_callbacks(prefix: str, radii: dict) -> None:
    """Register the callbacks for the ``{prefix}-tube-radius`` and
    ``{prefix}-sphere-radius`` stores and their increase, decrease and reset
    buttons (see ``components.common.menus.radius_menu_items``).

    Args:
        prefix: The view's id prefix, e.g. ``"graph"``.
        radii: Initial ``"tube"`` and ``"sphere"`` radii and the ``"step"``
            of one button press (see ``settings.config``).
    """
    step = radii["step"]

    for kind in ("tube", "sphere"):
        store = f"{prefix}-{kind}-radius"
        increase = f"{prefix}-increase-{kind}-radius-button"
        decrease = f"{prefix}-decrease-{kind}-radius-button"
        reset = f"{prefix}-reset-{kind}-radius-button"

        @callback(
            Output(store, "data"),
            Input(increase, "n_clicks"),
            Input(decrease, "n_clicks"),
            Input(reset, "n_clicks"),
            State(store, "data"),
            prevent_initial_call=True,
        )
        def change_radius(
            increase_clicks,
            decrease_clicks,
            reset_clicks,
            radius,
            # Bound now, since the loop variables change
            increase=increase,
            decrease=decrease,
            initial=radii[kind],
        ):
            if ctx.triggered_id == increase:
                return round(radius + step, 6)
            if ctx.triggered_id == decrease:
                if radius > step:
                    return round(radius - step, 6)
                return no_update
            return initial

    @callback(
        Output(f"{prefix}-decrease-tube-radius-button", "disabled"),
        Output(f"{prefix}-decrease-sphere-radius-button", "disabled"),
        Input(f"{prefix}-tube-radius", "data"),
        Input(f"{prefix}-sphere-radius", "data"),
    )
    def enable_decrease_radius(tube_radius, sphere_radius):
        # Spheres stay wider than the tubes they join
        return tube_radius <= step, sphere_radius <= tube_radius * 1.25
