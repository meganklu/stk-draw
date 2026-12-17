(() => {
    // Camera subscriptions while views are synced
    let subscriptions = [];
    // Set while copying a camera so the target's modified event is ignored
    let syncing = false;
    // Last seen state of each camera, to turn zooms and pans into changes
    const lastState = new Map();
    // The graph and molecule views while synced
    let linked = null;
    // Id of the synced view the user last moved, matched when sync turns on
    let lastMovedId = null;

    function trackMoves(e) {
        const view = e.target.closest && e.target.closest("#graph-view, #mol-view");
        if (view) {
            lastMovedId = view.id;
        }
    }
    document.addEventListener("pointerdown", trackMoves, true);
    document.addEventListener("wheel", trackMoves, { capture: true, passive: true });

    function getState(camera) {
        return {
            focalPoint: camera.getFocalPoint().slice(),
            distance: camera.getDistance(),
            parallelScale: camera.getParallelScale(),
        };
    }

    // Center and radius of the visible props' bounding box, or null if the
    // view is empty or a single point
    function getScene(view) {
        const b = view.renderer.computeVisiblePropBounds();
        if (b[0] > b[1] || b[2] > b[3] || b[4] > b[5]) {
            return null;
        }
        const radius = 0.5 * Math.hypot(b[1] - b[0], b[3] - b[2], b[5] - b[4]);
        if (!(radius > 0)) {
            return null;
        }
        return {
            center: [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2],
            radius: radius,
        };
    }

    // Copy the source camera's orientation to the target. With match, also
    // map its zoom and center proportionally from the source scene to the
    // target scene; otherwise apply the source's zoom ratio and pan (scaled
    // to the target scene) since the scenes differ in scale and center
    function copyCamera(source, target, match = false) {
        const sourceCamera = source.renderer.getActiveCamera();
        const targetCamera = target.renderer.getActiveCamera();
        const direction = sourceCamera.getDirectionOfProjection();
        let focalPoint = targetCamera.getFocalPoint().slice();
        let distance = targetCamera.getDistance();

        const sourceScene = getScene(source);
        const targetScene = getScene(target);
        const sceneScale = sourceScene && targetScene
            ? targetScene.radius / sourceScene.radius
            : null;

        const previous = lastState.get(sourceCamera);
        if (match && sceneScale) {
            const sourceFocalPoint = sourceCamera.getFocalPoint();
            focalPoint = targetScene.center.map(
                (c, i) => c + (sourceFocalPoint[i] - sourceScene.center[i]) * sceneScale
            );
            distance = sourceCamera.getDistance() * sceneScale;
            targetCamera.setParallelScale(sourceCamera.getParallelScale() * sceneScale);
        } else if (!match && previous) {
            const current = getState(sourceCamera);

            // Zoom
            distance *= current.distance / previous.distance;
            const parallelScale = targetCamera.getParallelScale()
                * (current.parallelScale / previous.parallelScale);
            targetCamera.setParallelScale(parallelScale);

            // Pan, so both views move the same amount relative to their scenes
            const panScale = sceneScale ?? (
                targetCamera.getParallelProjection()
                    ? parallelScale / current.parallelScale
                    : distance / current.distance
            );
            for (let i = 0; i < 3; i++) {
                focalPoint[i] += (current.focalPoint[i] - previous.focalPoint[i]) * panScale;
            }
        }

        targetCamera.setFocalPoint(...focalPoint);
        targetCamera.setPosition(
            focalPoint[0] - direction[0] * distance,
            focalPoint[1] - direction[1] * distance,
            focalPoint[2] - direction[2] * distance,
        );
        targetCamera.setViewUp(sourceCamera.getViewUp());
        targetCamera.orthogonalizeViewUp();
        target.renderer.resetCameraClippingRange();
        target.renderWindow.render();

        lastState.set(sourceCamera, getState(sourceCamera));
        lastState.set(targetCamera, getState(targetCamera));
    }

    // Don't sync camera changes made by resetting a view's camera, and track
    // the reset state so later zooms and pans are measured from it. Wraps the
    // react-vtk-js View's resetCamera (used by triggerResetCamera, mount and
    // the R key) since vtk.js objects like the renderer are frozen
    function ignoreResets(view) {
        if (view.stkDrawResetWrapped) {
            return;
        }
        view.stkDrawResetWrapped = true;
        const resetCamera = view.resetCamera;
        view.resetCamera = (...args) => {
            const wasSyncing = syncing;
            syncing = true;
            try {
                return resetCamera(...args);
            } finally {
                syncing = wasSyncing;
                const camera = view.renderer.getActiveCamera();
                if (lastState.has(camera)) {
                    lastState.set(camera, getState(camera));
                }
            }
        };
    }

    function link(source, target) {
        return source.renderer.getActiveCamera().onModified(() => {
            if (syncing) {
                return;
            }
            syncing = true;
            try {
                copyCamera(source, target);
            } finally {
                syncing = false;
            }
        });
    }

    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    window.dash_clientside.camera = {
        sync_cameras: function (enabled, graphViewId, molViewId) {
            subscriptions.forEach((s) => s.unsubscribe());
            subscriptions = [];
            lastState.clear();
            linked = null;

            if (!enabled) {
                return window.dash_clientside.no_update;
            }

            const graphView = window.stk_draw.getVtkView(graphViewId);
            const molView = window.stk_draw.getVtkView(molViewId);
            if (!graphView || !molView) {
                return window.dash_clientside.no_update;
            }

            // The other view matches the last moved view's camera (the graph's
            // if neither has been moved), proportionally to each scene
            const [source, target] = lastMovedId === molViewId
                ? [molView, graphView]
                : [graphView, molView];
            syncing = true;
            try {
                copyCamera(source, target, true);
            } finally {
                syncing = false;
            }

            ignoreResets(graphView);
            ignoreResets(molView);
            subscriptions = [link(graphView, molView), link(molView, graphView)];
            linked = { graphView, molView };
            return window.dash_clientside.no_update;
        },

        // Fit the near and far clipping planes to the new meshes without
        // moving the camera.
        // Prevent hydrogens from being cut off when after toggling hide -> show hydrogens
        update_clipping_range: function (bondsState, atomsState, viewId) {
            // Wait for the view to draw the new meshes
            requestAnimationFrame(() => requestAnimationFrame(() => {
                const view = window.stk_draw.getVtkView(viewId);
                if (view) {
                    view.renderer.resetCameraClippingRange();
                    view.renderWindow.render();
                }
            }));
            return window.dash_clientside.no_update;
        },

        // Reset button: reset the view's camera, and while synced match the
        // other view to it. Resets after a rebuild go through
        // triggerResetCamera instead, so they don't move the other view
        reset_camera: function (n_clicks, viewId) {
            const view = window.stk_draw.getVtkView(viewId);
            if (!view) {
                return window.dash_clientside.no_update;
            }
            view.resetCamera();

            const other = !linked ? null
                : view === linked.graphView ? linked.molView
                : view === linked.molView ? linked.graphView
                : null;
            if (other) {
                syncing = true;
                try {
                    copyCamera(view, other, true);
                } finally {
                    syncing = false;
                }
            }
            return window.dash_clientside.no_update;
        },
    };
})();
