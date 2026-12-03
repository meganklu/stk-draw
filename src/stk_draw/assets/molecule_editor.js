// Kekule.js molecule editors (components/common/molecule_editor.py), driven
// by the clientside callbacks in window.dash_clientside.molecule_editor.
// Each editor div (class "molecule-editor") has two stores next to it:
//   <id>-smiles  written here: SMILES of the molecules drawn
//   <id>-load    shown here by load(): a molfile ("" to clear), since Kekule
//                can't read SMILES without its OpenBabel add-on
(() => {
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    // Minimal tools
    function commonToolButtons() {
        const B = Kekule.ChemWidget.ComponentWidgetNames;
        return [B.newDoc, B.undo, B.redo, B.copy, B.cut, B.paste, B.zoomIn, B.zoomOut];
    }
    function chemToolButtons() {
        const B = Kekule.ChemWidget.ComponentWidgetNames;
        return [B.manipulate, B.erase, B.molBond, B.molAtom, B.molRing, B.molCharge];
    }

    // With no charge, Kekule's charge button (shown while one atom is
    // selected) reads "+/-" as text. Mark it with stkd-charge-zero so CSS
    // (assets/styles.css) shows the charge tool's icon instead.
    function patchChargeModifier() {
        const proto = Kekule.Editor.ObjModifier.Charge.prototype;
        if (proto._stkdPatched) {
            return;
        }
        const load = proto.doLoadFromTargets;
        proto.doLoadFromTargets = function (...args) {
            const result = load.apply(this, args);
            const widget = this.getWidget();
            if (this._valueStorage.charge) {
                widget.removeClassName("stkd-charge-zero");
            } else {
                widget.addClassName("stkd-charge-zero");
            }
            return result;
        };
        proto._stkdPatched = true;
    }

    // Kekule's 2D atom color table (by atomic number) is shared by every
    // editor. Keep original colors for elements without stk-draw custom colors.
    let defaultAtomColors = null;

    // Latest molfile to show in each editor, by editor id, so an editor
    // created (or re-created) later shows it
    const molfiles = {};

    function debounce(fn, ms) {
        let timer;
        return (...args) => {
            clearTimeout(timer);
            timer = setTimeout(() => fn(...args), ms);
        };
    }

    // Atom colors (settings/atom_colors.py) from the editor div's
    // data-atom-colors, {"light": {Z: "#rrggbb"}, "dark": {...}}, with Z = -1
    // for elements not in the table
    function applyTheme(el, composer, colorMode) {
        const R = Kekule.Render;
        const table = R.atomColors[R.RendererType.R2D];
        if (!defaultAtomColors) {
            defaultAtomColors = table.slice();
        }
        const scheme = JSON.parse(el.dataset.atomColors || "{}")[colorMode] || {};
        for (let z = 0; z < defaultAtomColors.length; z++) {
            table[z] = scheme[z] || scheme[-1] || defaultAtomColors[z];
        }
        const carbon = scheme[6] || "#000000";
        const font = getComputedStyle(el).fontFamily;
        const configs = composer.getEditor().getRenderConfigs();
        const colors = configs.getColorConfigs();
        colors.setUseAtomSpecifiedColor(true);
        colors.setAtomColor(carbon);
        colors.setBondColor(carbon);
        colors.setLabelColor(carbon);
        colors.setGlyphStrokeColor(carbon);
        configs.getTextFontConfigs().setAtomFontFamily(font);
        configs.getTextFontConfigs().setLabelFontFamily(font);

        // Hover, selection and lasso markers in the theme's primary color.
        // Kekule draws them translucent, which gives the "light" variant.
        const primary = getComputedStyle(el)
            .getPropertyValue("--mantine-primary-color-filled")
            .trim();
        if (primary) {
            const markers = composer.getEditor().getEditorConfigs().getUiMarkerConfigs();
            markers.setHotTrackerColor(primary);
            markers.setSelectionMarkerStrokeColor(primary);
            markers.setSelectionMarkerFillColor(primary);
            markers.setSelectingMarkerStrokeColor(primary);
            markers.setSelectingBrushMarkerStrokeColor(primary);
            markers.setTrackMarkerStrokeColor(primary);
        }
        composer.getEditor().repaint({forceRecalc: true});
    }

    // Send the drawn molecules to the <id>-smiles store, as one SMILES with
    // "." between molecules
    function emit(el, composer) {
        if (composer._loading) {
            return;
        }
        const data = composer
            .exportObjs(Kekule.Molecule)
            .filter((mol) => mol.getNodeCount() > 0)
            .map((mol) => Kekule.IO.saveFormatData(mol, "smi"))
            .join(".");
        window.dash_clientside.set_props(`${el.id}-smiles`, {data});
    }

    function show(composer, molfile) {
        // Don't send a molecule from Python back to Python
        composer._loading = true;
        try {
            if (molfile) {
                composer.setChemObj(Kekule.IO.loadFormatData(molfile, "mol"));
            } else {
                composer.newDoc();
            }
        } finally {
            // Edit events fire after the change
            setTimeout(() => {
                composer._loading = false;
            }, 0);
        }
    }

    function colorMode() {
        return document.documentElement.dataset.mantineColorScheme === "dark" ? "dark" : "light";
    }

    // The editor in the div with this id, created if the div is new (it can be
    // replaced when the modal is re-rendered). Null if the div is not shown,
    // since Kekule lays out its toolbars from the div's size.
    function getEditor(id) {
        const el = document.getElementById(id);
        if (!el || el.offsetWidth === 0) {
            return null;
        }
        if (el._composer) {
            return el._composer;
        }
        // Kekule takes over the element it is given and sets its size, so give
        // it a child that fills the editor div (which Dash sizes)
        const host = document.createElement("div");
        el.appendChild(host);
        patchChargeModifier();
        const composer = new Kekule.Editor.Composer(host);
        composer.setDimension("100%", "100%");
        composer.setEnableStyleToolbar(false);
        composer.setCommonToolButtons(commonToolButtons());
        composer.setChemToolButtons(chemToolButtons());
        // Selecting atoms or bonds shows only the atom and bond menus
        // Removed the color and text format options
        composer.setAllowedObjModifierCategories([
            Kekule.Editor.ObjModifier.Category.CHEM_STRUCTURE,
        ]);
        composer.on("editObjsUpdated", debounce(() => emit(el, composer), 300));
        el._composer = composer;
        applyTheme(el, composer, colorMode());
        show(composer, molfiles[id] || "");
        return composer;
    }

    window.dash_clientside.molecule_editor = {
        // Show a molfile ("" to clear) in the editor with this id
        load: function (molfile, id) {
            molfiles[id] = molfile || "";
            const el = document.getElementById(id);
            if (el && el._composer) {
                show(el._composer, molfiles[id]);
            } else {
                // A new editor shows molfiles[id]
                getEditor(id);
            }
            return window.dash_clientside.no_update;
        },

        // Create or resize the editor when it may have been shown, and close
        // its popup panels when it is hidden. The inputs only trigger it; the
        // last argument is the editor id.
        show: function (...args) {
            const id = args[args.length - 1];
            // Wait for the editor's tab or panel to be shown before measuring
            requestAnimationFrame(() => {
                const composer = getEditor(id);
                if (composer) {
                    composer.resized();
                } else if (window.Kekule) {
                    // Kekule closes its panels on clicks outside them, but not
                    // when the editor is hidden another way (e.g., Escape
                    // closing the modal)
                    Kekule.Widget.globalManager.hidePopupWidgets();
                }
            });
            return window.dash_clientside.no_update;
        },

        // Recolor the editor with this id for the color mode ("light" or "dark")
        recolor: function (mode, id) {
            // Wait for the page's CSS variables to switch to the new mode
            requestAnimationFrame(() => {
                const el = document.getElementById(id);
                if (el && el._composer) {
                    applyTheme(el, el._composer, mode);
                }
            });
            return window.dash_clientside.no_update;
        },
    };

    // Kekule's hints are native title tooltips, which the browser draws and CSS
    // can't style. Show them in a tooltip styled like dmc.Tooltip instead
    // (.molecule-editor-tooltip in styles.css). Kekule's popup panels are in
    // .K-Top-Layer, outside the editor div.
    const TOOLTIP_TARGETS = [".molecule-editor", ".K-Top-Layer"]
        .flatMap((scope) => [`${scope} [title]`, `${scope} [data-tooltip]`])
        .join(", ");
    // px between the tooltip and the pointer, as for the dmc.FloatingTooltip on
    // the building block view (offset=15)
    const TOOLTIP_OFFSET = 15;

    function setupTooltips() {
        const tooltip = document.createElement("div");
        tooltip.className = "molecule-editor-tooltip";
        tooltip.hidden = true;
        document.body.appendChild(tooltip);
        let target = null;

        function hide() {
            target = null;
            tooltip.hidden = true;
        }

        // Below and to the right of the pointer (like dmc.FloatingTooltip)
        // flipped to the other side near the window's right or bottom edge
        function place(x, y) {
            const size = tooltip.getBoundingClientRect();
            let left = x + TOOLTIP_OFFSET;
            if (left + size.width > window.innerWidth) {
                left = Math.max(x - TOOLTIP_OFFSET - size.width, 0);
            }
            let top = y + TOOLTIP_OFFSET;
            if (top + size.height > window.innerHeight) {
                top = Math.max(y - TOOLTIP_OFFSET - size.height, 0);
            }
            tooltip.style.left = `${left}px`;
            tooltip.style.top = `${top}px`;
        }

        // Follow the pointer while the tooltip is shown
        document.addEventListener("pointermove", (event) => {
            if (!tooltip.hidden && event.pointerType !== "touch") {
                place(event.clientX, event.clientY);
            }
        });

        document.addEventListener("pointerover", (event) => {
            // Mouse, trackpad and pen hover to show tooltips.
            if (event.pointerType === "touch") {
                hide();
                return;
            }
            const el = event.target.closest?.(TOOLTIP_TARGETS) || null;
            if (el === target) {
                return;
            }
            target = el;
            if (!el) {
                tooltip.hidden = true;
                return;
            }
            // Move the hint off title so the browser doesn't show it too.
            // Kekule may set title again when the hint changes.
            if (el.hasAttribute("title")) {
                el.dataset.tooltip = el.getAttribute("title");
                el.removeAttribute("title");
            }
            if (!el.dataset.tooltip) {
                tooltip.hidden = true;
                return;
            }
            tooltip.textContent = el.dataset.tooltip;
            tooltip.hidden = false;
            place(event.clientX, event.clientY);
        });
        document.addEventListener("pointerdown", hide, true);
        document.addEventListener("scroll", hide, true);
    }

    if (document.body) {
        setupTooltips();
    } else {
        document.addEventListener("DOMContentLoaded", setupTooltips);
    }
})();
