(() => {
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

    const SEND_INTERVAL_MS = 80; // ~12 updates per second (for remote server)

    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    window.dash_clientside.drag = {
        set_drag_info: function (viewId, mode) {
            const container = document.getElementById(viewId);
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
            let dragId = null;
            let frame = null;
            let last = [0, 0, 0];
            let total = [0, 0, 0];
            let sent = [0, 0, 0];
            let lastSend = 0;
            let moved = false;
            let suppressClick = false;

            const send = (status) => {
                window.dash_clientside.set_props("drag-info", {
                    data: {
                        dragging: status,
                        dragId: dragId,
                        dx: total[0],
                        dy: total[1],
                        dz: total[2]
                    }
                });
                sent = total.slice();
                lastSend = performance.now();
            }

            const flush = () => {
                frame = null;
                if (!dragging) {
                    return;
                }

                if (total[0] == sent[0] && total[1] == sent[1] && total[2] == sent[2]) {
                    return; // unchanged
                }

                if (performance.now() - lastSend >= SEND_INTERVAL_MS) {
                    send(true);
                } else {
                    frame = requestAnimationFrame(flush); // try again next frame
                }
            };

            const pointerToWorld = (e) => {
                const [x, y] = toDisplay(view, e);
                return view.openglRenderWindow.displayToWorld(x, y, depth, view.renderer);
            };

            container.addEventListener("pointerdown", (e) => {
                suppressClick = false;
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
                dragId = Date.now();
                total = [0, 0, 0];
                sent = [0, 0, 0];
                dragging = true;
                moved = false;
                last = pointerToWorld(e);
            }, true);

            window.addEventListener("pointermove", (e) => {
                if (!dragging) {
                    return;
                }

                const current = pointerToWorld(e);

                for (let i = 0; i < 3; i++) {
                    total[i] += current[i] - last[i];
                }

                last = current;
                moved = true;

                if (!frame) {
                    frame = requestAnimationFrame(flush);
                }
            }, true);

            window.addEventListener("pointerup", () => {
                if (!dragging) {
                    return;
                }

                dragging = false;

                if (frame) {
                    cancelAnimationFrame(frame);
                    frame = null;
                }
                send(false);
                suppressClick = moved;
            }, true);

            container.addEventListener("click", (e) => {
                if (suppressClick) {
                    suppressClick = false;
                    e.stopPropagation(); // prevent dash_vtk from seeing click after drag released
                } 
            }, true)

            return window.dash_clientside.no_update;
        }
    }
})();