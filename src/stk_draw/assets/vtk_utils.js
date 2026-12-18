(() => {
    if (!window.stk_draw) {
        window.stk_draw = {};
    }

    // Walk up React's fiber tree from the dash_vtk View's container div to the
    // react-vtk-js View instance, which owns the renderer and render windows.
    window.stk_draw.getVtkView = function (id) {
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
    };

    // react-vtk-js Views reset their camera when R is pressed while the mouse
    // is over them (hasFocus, set on mouse enter).
    // Keep hasFocus false to disable hotkey
    function disableResetKey(instance) {
        Object.defineProperty(instance, "hasFocus", {
            get: () => false,
            set: () => {},
            configurable: true,
        });
    }

    // dash_vtk drops mesh updates that arrive while its lazy components are
    // still mounting, which leaves a new view blank. Each mount adds actors, so
    // once a view's count stops changing, ask for its meshes again. The modal
    // view mounts each time its modal opens, so each view is tracked by itself.
    const QUIET_MS = 1000;
    const WATCH_MS = 20000;
    const POLL_MS = 100;
    const views = [
        "graph-view",
        "mol-view",
        "bb-view",
    ];
    const watched = new Map();

    setInterval(() => {
        const now = Date.now();
        for (const id of views) {
            const instance = window.stk_draw.getVtkView(id);
            if (!instance) {
                watched.delete(id);
                continue;
            }
            let view = watched.get(id);
            if (!view || view.instance !== instance) {
                disableResetKey(instance);
                view = { instance, mountedAt: now, lastChange: now, count: null, sentCount: null };
                watched.set(id, view);
            }
            if (now - view.mountedAt > WATCH_MS) {
                continue;
            }
            const count = instance.renderer.getActors().length;
            if (count !== view.count) {
                view.count = count;
                view.lastChange = now;
            } else if (count !== view.sentCount && now - view.lastChange >= QUIET_MS) {
                view.sentCount = count;
                window.dash_clientside.set_props(`${id}-settled`, { data: now });
            }
        }
    }, POLL_MS);
})();
