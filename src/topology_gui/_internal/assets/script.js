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

if (!window.dash_clientside) {
    window.dash_clientside = {};
}

window.dash_clientside.clientside = {
    set_drag_info: function (containerId, viewId, mode, selectedVertex) {
        const container = document.getElementById(containerId);
        if (!container) {
            return window.dash_clientside.no_update;
        }

        container.dataset.mode = mode;
        container.dataset.vertexPosition = selectedVertex ? JSON.stringify(selectedVertex.position) : "";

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
            if (!container.dataset.vertexPosition) {
                return;
            }
            const point = JSON.parse(container.dataset.vertexPosition);
            depth = view.openglRenderWindow.worldToDisplay(point[0], point[1], point[2], view.renderer)[2];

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
        return window.dash_clientside.no_update
    }
}