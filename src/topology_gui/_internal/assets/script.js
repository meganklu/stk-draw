function getVtkView(id) {
    const view = document.getElementById(id);
    if (!view) {
        return null;
    }
    const key = Object.keys(view).find(
        (k) => k.startsWith("__reactFiber$") || k.startsWith("__reactInternalInstance$")
    );
    let fiber = key ? view[key] : null;

    // Walk up to the class component that owns the renderer
    while (fiber) {
        const inst = fiber.stateNode;
        if (inst && inst.renderer && inst.openglRenderWindow) {
            return inst;
        }
        fiber = fiber.return;
    }
    return null; 
}

function toDisplay(view, e) {
    const rect = view.containerRef.current.getBoundingClientRect();
    const [w, h] = view.openglRenderWindow.getSize();
    return [
        (w / rect.width) * (e.clientX - rect.left),
        (h / rect.height) * (rect.height - (e.clientY - rect.top)),
    ];
}

function hexadecimalToRGB(hex) {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    
    return [r, g, b];
}

if (!window.dash_clientside) {
    window.dash_clientside = {};
}

window.dash_clientside.clientside = {
    set_drag_info: function (containerId, viewId, mode) {
        const container = document.getElementById(containerId);
        if (!container) {
            return window.dash_clientside.no_update;
        }

        container.dataset.mode = mode;

        if (container.dataset.dragInitialized) {
            return window.dash_clientside.no_update;
        }
        container.dataset.dragInitialized = true;

        let dragging = false;
        let view = null;
        let depth = 0;
        let last = [0, 0, 0];
        let pending = [0, 0, 0];
        let frame = null;

        const send = (status) => {
            window.dash_clientside.set_props("drag-info", {
                data: {
                    dragging: status,
                    dx: pending[0],
                    dy: pending[1],
                    dz: pending[2]
                }
            });
            pending = [0, 0, 0];
        }

        const flush = () => {
            frame = null;
            if (pending[0] !== 0 || pending[1] !== 0 || pending[2] !== 0) {
                send(true);
            }
        };

        const pointerToWorld = (e) => {
            const [x, y] = toDisplay(view, e);
            return view.openglRenderWindow.displayToWorld(x, y, depth, view.renderer);
        };

        container.addEventListener("pointerdown", (e) => {
            if (Number(container.dataset.mode) !== 2 || e.button !== 0) {
                return;
            }

            view = getVtkView(viewId);
            if (!view) {
                return;
            }

            // Depth of the selected vertex
            const [x, y] = toDisplay(view, e).map(Math.round);
            const hit = view.pick(x, y, x, y)
                .find((h) => h.representationId === "highlight-vertex-rep");
            if (!hit) return;

            depth = hit.displayPosition[2];
            dragging = true;
            last = pointerToWorld(e);
        }, true);

        container.addEventListener("pointermove", (e) => {
            if (!dragging) {
                return;
            }

            const current = pointerToWorld(e);

            for (let i = 0; i < 3; i++) {
                pending[i] += current[i] - last[i];
            }

            last = current;

            if (!frame) {
                frame = requestAnimationFrame(flush);
            }
        }, true);

        container.addEventListener("pointerup", () => {
            if (!dragging) {
                return;
            }

            dragging = false;

            if (frame) {
                cancelAnimationFrame(frame);
                frame = null;
            }
            send(false);
        }, true);
        return window.dash_clientside.no_update;
    },
    change_vertex_colors: function (n_clicks, graphData) {
        if (!graphData) {
            return window.dash_clientside.no_update;
        }
        const typeColors = { ...graphData.type_colors };
        for (let type in typeColors) {
            let id = type + "-color";
            let input = document.getElementById(id);
            if (input) {
                let hex = input.value;
                let rgb = hexadecimalToRGB(hex);
                typeColors[type] = rgb;
            }
        }
        window.dash_clientside.set_props("graph", {
                data: {
                    ...graphData, 
                    type_colors: typeColors
                }
            });
        return false;
    }
}