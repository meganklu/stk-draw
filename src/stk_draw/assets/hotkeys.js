// Hotkeys, bound from the table in settings/hotkeys.py (passed in through the
// "hotkeys" store). hotkeys-js's default filter skips events from text fields
// (input, textarea, select, contenteditable).
(() => {
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    // Mark Windows/Linux on <html> so styles.css shows hotkey labels for
    // them (e.g., Ctrl+S) rather than Mac's (e.g., ⌘S). navigator.platform is the
    // fallback for browsers without userAgentData (Safari, Firefox).
    const platform = navigator.userAgentData?.platform || navigator.platform || "";
    if (!/mac|iphone|ipad/i.test(platform)) {
        document.documentElement.classList.add("os-other");
    }

    // Handlers for hotkeys that don't click a button, by table name. keys and
    // options default to the table's keys and scope.
    const HANDLERS = {
        // Click the rail's open dcc.Upload file input, beside its button, to
        // open the file dialog
        "workspace-open": {
            handler(event) {
                event.preventDefault();
                document
                    .getElementById("rail-open-button")
                    ?.parentElement.querySelector("input[type=file]")
                    ?.click();
            },
        },
        // Switch the interaction mode control (values from its data in menu.py)
        "graph-navigate-mode": {
            handler(event) {
                event.preventDefault();
                dash_clientside.set_props("graph-interaction-mode-control", {value: "1"});
            },
        },
        "graph-manipulate-mode": {
            handler(event) {
                event.preventDefault();
                dash_clientside.set_props("graph-interaction-mode-control", {value: "2"});
            },
        },
        // Hold shift to select multiple. hotkeys-js never calls a handler bound
        // to a lone modifier ('shift'), so listen to every key and check for
        // Shift. Bound in every scope, so letting go always turns it off.
        "graph-select-multiple": {
            keys: "*",
            options: { keyup: true, scope: "all" },
            handler(event) {
                if (event.key === "Shift") {
                    dash_clientside.set_props("graph-select-multiple", {
                        data: event.type === "keydown",
                    });
                }
            },
        },
    };

    // Scope for a key press: "workspace" while the workspace is shown and no
    // modal, drawer, or popover (role="dialog") is open (e.g., backspace
    // in a modal doesn't delete vertices), and "graph" while the topology
    // graph card is also shown (not collapsed). Menus (role="menu") don't count.
    function currentScope() {
        const workspace = document.getElementById("workspace");
        if (!workspace || !workspace.checkVisibility()) {
            return "none";
        }
        for (const dialog of document.querySelectorAll('[role="dialog"]')) {
            if (dialog.checkVisibility()) {
                return "dialog";
            }
        }
        // A collapsed splitter pane keeps the card's border showing, so check
        // the pane rather than the card's size
        const graphCard = document.getElementById("graph-card");
        if (
            graphCard?.checkVisibility() &&
            !graphCard.closest('.mantine-Splitter-pane[data-collapsed="true"]')
        ) {
            return "graph";
        }
        return "workspace";
    }

    // hotkeys-js has one scope at a time, so a hotkey is bound in its scope
    // and in the scopes inside it: workspace hotkeys also work in "graph"
    const INNER_SCOPES = { workspace: ["graph"] };

    function bind(keys, options, handler) {
        for (const scope of [options.scope, ...(INNER_SCOPES[options.scope] || [])]) {
            hotkeys(keys, { ...options, scope }, handler);
        }
    }

    // hotkeys-js listens on document, so this capture listener on window
    // sets the scope before it handles the key.
    window.addEventListener("keydown", () => hotkeys.setScope(currentScope()), true);

    function clickButton(id) {
        return (event) => {
            // Stop the browser's own shortcut (e.g., select all text or bookmark)
            event.preventDefault();
            const button = document.getElementById(id);
            if (button && !button.disabled) {
                button.click();
            }
        };
    }

    let registered = false;

    window.dash_clientside.hotkeys = {
        register(table) {
            if (registered || !table) {
                return;
            }
            registered = true;
            for (const [name, hotkey] of Object.entries(table)) {
                if (hotkey.button) {
                    bind(hotkey.keys, { scope: hotkey.scope }, clickButton(hotkey.button));
                } else if (HANDLERS[name]) {
                    const {
                        keys = hotkey.keys,
                        options = { scope: hotkey.scope },
                        handler,
                    } = HANDLERS[name];
                    bind(keys, options, handler);
                } else {
                    console.warn(`No handler for hotkey "${name}"`);
                }
            }
        },
    };
})();
