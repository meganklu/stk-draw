(() => {
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    window.dash_clientside.export = {
        // Save the view as a PNG through its card's "<prefix>-png-download",
        // where the view id is "<prefix>-view" (graph or mol)
        export_graphics: function (n_clicks, viewId, graphData) {
            const view = window.stk_draw.getVtkView(viewId);
            if (!view) {
                return window.dash_clientside.no_update;
            }
            const prefix = viewId.replace(/-view$/, "");
            const suffix = prefix === "mol" ? "molecule" : prefix;
            Promise.all(view.renderWindow.captureImages("image/png")).then(([dataUrl]) => {
                window.dash_clientside.set_props(`${prefix}-png-download`, {
                    data: {
                        content: dataUrl.split(",")[1],
                        filename: `${graphData.name}_${suffix}.png`,
                        base64: true,
                    },
                });
            });
            return window.dash_clientside.no_update;
        },
    };
})();
