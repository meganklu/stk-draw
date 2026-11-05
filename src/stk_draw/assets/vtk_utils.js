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

    // dash_vtk drops mesh updates that arrive while its lazy components are
    // still mounting, which leaves the initial views blank. Each mount adds
    // actors, so once the counts stop changing, ask for the meshes again.
    const QUIET_MS = 1000;
    const WATCH_MS = 20000;
    const POLL_MS = 100;
    const views = ["topology-graph-view", "stk-molecule-view"];
    const start = Date.now();
    let lastCounts = null;
    let lastChange = start;
    let sentCounts = null;

    const watcher = setInterval(() => {
        const instances = views.map(window.stk_draw.getVtkView);
        if (instances.every(Boolean)) {
            const counts = instances
                .map((view) => view.renderer.getActors().length)
                .join();
            if (counts !== lastCounts) {
                lastCounts = counts;
                lastChange = Date.now();
            } else if (counts !== sentCounts && Date.now() - lastChange >= QUIET_MS) {
                sentCounts = counts;
                window.dash_clientside.set_props("vtk-settled", { data: Date.now() });
            }
        }
        if (Date.now() - start > WATCH_MS) {
            clearInterval(watcher);
        }
    }, POLL_MS);
})();
