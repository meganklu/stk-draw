(() => {
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    // The view's image as a base64 PNG (no data URL prefix)
    function capturePng(view) {
        return Promise.all(view.renderWindow.captureImages("image/png")).then(
            ([dataUrl]) => dataUrl.split(",")[1]
        );
    }

    // File name of a view's image
    function pngFilename(prefix, graphData) {
        const suffix = prefix === "mol" ? "molecule" : prefix;
        return `${graphData.name}_${suffix}.png`;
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
            capturePng(view).then((content) => {
                window.dash_clientside.set_props(`${prefix}-png-download`, {
                    data: {
                        content,
                        filename: pngFilename(prefix, graphData),
                        base64: true,
                    },
                });
            });
            return window.dash_clientside.no_update;
        },

        // Export modal: capture the selected views ("graph", "mol").
      // One image downloads as a PNG and multiple go to the server to be zipped
        // (callbacks/shell/export_images.py). Closes the modal.
        export_images: function (n_clicks, selected, graphData) {
            const prefixes = (selected || []).filter((prefix) =>
                window.stk_draw.getVtkView(`${prefix}-view`)
            );
            if (!n_clicks || !prefixes.length) {
                return window.dash_clientside.no_update;
            }
            Promise.all(
                prefixes.map((prefix) => capturePng(window.stk_draw.getVtkView(`${prefix}-view`)))
            ).then((images) => {
                const filenames = prefixes.map((prefix) => pngFilename(prefix, graphData));
                if (images.length === 1) {
                    window.dash_clientside.set_props("export-images-download", {
                        data: { content: images[0], filename: filenames[0], base64: true },
                    });
                } else {
                    window.dash_clientside.set_props("export-images-captured", {
                        data: {
                            files: Object.fromEntries(filenames.map((name, i) => [name, images[i]])),
                            filename: `${graphData.name}_images.zip`,
                        },
                    });
                }
            });
            return false;
        },
    };
})();
