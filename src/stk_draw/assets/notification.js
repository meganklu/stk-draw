(() => {
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    const CLOSE_CHECK_INTERVAL_MS = 500;
    // Id of the notification held in the last-notification store, and its watcher
    let watchedId = null;
    let watcher = null;

    function openNotifications() {
        const store = window.dash_mantine_components.appNotifications.store;
        return [...store.notifications, ...store.queue];
    }

    // Clear the last-notification store once its notification has closed
    // (auto-closed or dismissed). Polls since dmc does not expose a close event.
    function watchUntilClosed(id) {
        if (id === watchedId) {
            return;
        }
        clearInterval(watcher);
        watchedId = id;
        watcher = setInterval(() => {
            if (!openNotifications().some(n => n.id === watchedId)) {
                clearInterval(watcher);
                watcher = null;
                watchedId = null;
                window.dash_clientside.set_props("last-notification", { data: null });
            }
        }, CLOSE_CHECK_INTERVAL_MS);
    }

    window.dash_clientside.notification = {
        // NotificationContainer resets sendNotifications to [] right after showing
        // them, so read the last notification from Mantine's own store instead.
        save_last_notification: function () {
            const all = openNotifications();
            if (all.length === 0) {
                return window.dash_clientside.no_update;
            }
            const last = all[all.length - 1];
            const { id, color, autoClose, loading, style } = last;
            // Callbacks compare the message's text, and one holding components
            // (e.g., italics) is a React element that can't go in a store
            const message = typeof last.message === "string" ? last.message : "";
            watchUntilClosed(id);
            return { id, message, color, autoClose, loading, style };
        },
    };
})();
