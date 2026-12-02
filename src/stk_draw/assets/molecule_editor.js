(() => {
    if (!window.stk_draw) {
        window.stk_draw = {};
    }
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    // Walk up React's fiber tree from a dash_bio Jsme's container div to the
    // component instance, which owns the JSME applet.
    function getJsme(id) {
        const container = document.querySelector(`#${id} > div`);
        if (!container) {
            return null;
        }
        const key = Object.keys(container).find((k) => k.startsWith("__reactFiber$"));
        let fiber = key ? container[key] : null;
        while (fiber) {
            const inst = fiber.stateNode;
            if (inst && inst.jsmeApplet) {
                return inst;
            }
            fiber = fiber.return;
        }
        return null;
    }

    // Show the component's SMILES. JSME ignores an empty SMILES rather than
    // clearing the editor, so reset it instead.
    function readSmiles(inst) {
        if (inst.props.smiles) {
            inst.jsmeApplet.readGenericMolecularInput(inst.props.smiles);
        } else {
            inst.jsmeApplet.reset();
        }
    }

    // JSME sizes itself (and lays out its molecule) when it is created, so an
    // editor created inside a hidden tab is collapsed. Resize it and re-read the
    // molecule so it is centered in the new size.
    window.stk_draw.resizeJsme = function (id) {
        const inst = getJsme(id);
        if (inst) {
            inst.jsmeApplet.setSize(inst.props.width, inst.props.height);
            readSmiles(inst);
        }
    };

    // dash_bio.Jsme leaves the old molecule when its SMILES is set to "".
    window.stk_draw.clearJsmeIfEmpty = function (id) {
        const inst = getJsme(id);
        if (inst && !inst.props.smiles) {
            inst.jsmeApplet.reset();
        }
    };

    window.dash_clientside.jsme = {
        // Resize the building block editor when its tab is opened
        resize_bb_editor: function (tab) {
            if (tab === "edit-bb") {
                // Wait for the panel to be shown before measuring
                requestAnimationFrame(() => window.stk_draw.resizeJsme("bb-jsme-editor"));
            }
            return window.dash_clientside.no_update;
        },

        // Clear the building block editor when its SMILES is emptied
        clear_bb_editor: function (smiles) {
            if (!smiles) {
                // Wait for dash_bio.Jsme to receive the new SMILES
                requestAnimationFrame(() => window.stk_draw.clearJsmeIfEmpty("bb-jsme-editor"));
            }
            return window.dash_clientside.no_update;
        },
    };
})();
