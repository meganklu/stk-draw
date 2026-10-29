(() => {
    // Camera subscriptions while views are synced
    let subscriptions = [];
    // Set while copying a camera so the target's modified event is ignored
    let syncing = false;
    // Last seen state of each camera, to turn zooms and pans into changes
    const lastState = new Map();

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

            if (!enabled) {
                return window.dash_clientside.no_update;
            }

            const graphView = window.stk_draw.getVtkView(graphViewId);
            const molView = window.stk_draw.getVtkView(molViewId);
            if (!graphView || !molView) {
                return window.dash_clientside.no_update;
            }

            // Molecule matches the graph's camera, proportionally to each
            // scene, when sync is turned on
            syncing = true;
            try {
                copyCamera(graphView, molView, true);
            } finally {
                syncing = false;
            }

            subscriptions = [link(graphView, molView), link(molView, graphView)];
            return window.dash_clientside.no_update;
        },
    };
})();
