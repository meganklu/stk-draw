(() => {
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    window.dash_clientside.export = {
        export_graphics: function (n_clicks, viewId, graphData) {
        const view = window.stk_draw.getVtkView(viewId);
        if (!view) {
          return window.dash_clientside.no_update;
        }
        const suffix = viewId.includes("molecule") ? "molecule" : "graph";
        Promise.all(view.renderWindow.captureImages("image/png")).then(([dataUrl]) => {
            window.dash_clientside.set_props("download-graphics", {
                data: {
                    content: dataUrl.split(",")[1],
                    filename: `${graphData.name}_${suffix}.png`,
                    base64: true,
                },
            });
        });
        return window.dash_clientside.no_update;
      }
    }
})();
