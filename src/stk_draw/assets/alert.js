(() => {
    // Alert indices that already have a close timer
    const scheduled = new Set();

    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    window.dash_clientside.alert = {
        schedule_close: function (alerts) {
            for (const alert of alerts || []) {
                const id = alert && alert.props && alert.props.id;
                if (!id || scheduled.has(id.index) || alert.props.is_open === false) {
                    continue;
                }
                scheduled.add(id.index);
                setTimeout(() => {
                    window.dash_clientside.set_props(id, { is_open: false });
                }, id.duration);
            }
            return window.dash_clientside.no_update;
        },
    };
})();
