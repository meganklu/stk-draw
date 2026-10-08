if (!window.dash_clientside) {
    window.dash_clientside = {};
}
window.dash_clientside.clientside = {
    set_drag_info: function (id, mode) {
        if (mode == "Manipulate") {
            const container = document.getElementById(id);
            if (!container) {
                return window.dash_clientside.no_update;
            }

            container.dataset.mode = mode;

            if (container.dataset.dragInitialized) {
                return window.dash_clientside.no_update;
            }
            container.dataset.dragInitialized = true;

            let dragging = false;
            let lastX = 0, lastY = 0;
            let pendingDx = 0, pendingDy = 0;
            let frame = null;

            const send = (status) => {
                window.dash_clientside.set_props("drag-info", {
                    data: {
                        dragging: status,
                        dx: pendingDx,
                        dy: pendingDy
                    }
                });
                pendingDx = 0;
                pendingDy = 0;
            }

            const flush = () => {
                frame = null;
                if (pendingDx !== 0 || pendingDy !== 0) {
                    send(true);
                }
            };

            container.addEventListener("pointerdown", (e) => {
                if (container.dataset.mode !== "Manipulate" || e.button !== 0) {
                    return;
                }
                dragging = true;
                lastX = e.clientX;
                lastY = e.clientY;
            }, true);

            container.addEventListener("pointermove", (e) => {
                if (!dragging) {
                    return;
                }
                
                pendingDx += e.clientX - lastX;
                pendingDy += e.clientY - lastY;
                lastX = e.clientX;
                lastY = e.clientY;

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
        }
        return window.dash_clientside.no_update
    }
}