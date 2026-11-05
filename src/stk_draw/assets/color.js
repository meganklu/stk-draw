(() => {
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    window.dash_clientside.color = {
        change_color_mode: function (switchOn) {
            document.documentElement.setAttribute("data-mantine-color-scheme", switchOn ? "light" : "dark");
            return window.dash_clientside.no_update
        },

        change_vertex_colors: function (n_clicks, graphData) {
            if (!graphData) {
                return [
                    window.dash_clientside.no_update,
                ];
            }
            const typeColors = { ...graphData.vertex_type_colors };
            for (let type in typeColors) {
                let id = type + "-color";
                let input = document.getElementById(id);
                if (input) {
                    typeColors[type] = input.value.match(/\d+/g).map(Number);
                }
            }
            const patch = new window.dash_clientside.Patch();
            patch.assign(["vertex_type_colors"], typeColors);
            return patch.build();
        },
    };
})();
