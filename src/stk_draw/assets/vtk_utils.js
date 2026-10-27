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
})();
