(() => {
    function hexadecimalToRGB(hex) {
        const r = parseInt(hex.slice(1, 3), 16);
        const g = parseInt(hex.slice(3, 5), 16);
        const b = parseInt(hex.slice(5, 7), 16);

        return [r, g, b];
    }

    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    window.dash_clientside.color = {
        change_color_mode: function (switchOn) {
            document.documentElement.setAttribute("data-bs-theme", switchOn ? "light" : "dark");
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
                    let hex = input.value;
                    let rgb = hexadecimalToRGB(hex);
                    typeColors[type] = rgb;
                }
            }
            const patch = new window.dash_clientside.Patch();
            patch.assign(["vertex_type_colors"], typeColors);
            return patch.build();
        },
    };
})();
