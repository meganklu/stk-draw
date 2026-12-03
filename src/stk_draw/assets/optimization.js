(() => {
    if (!window.dash_clientside) {
        window.dash_clientside = {};
    }

    window.dash_clientside.optimization = {
        // Apply an optimization result (mol-optimize-result) only if it is for
        // the current request (mol-optimizer). A canceled optimization keeps
        // running on the server, so its result can still arrive and is dropped.
        apply_result: function (result, request) {
            const no_update = window.dash_clientside.no_update;
            if (!result || !request || result.id !== request.notification.id) {
                return [no_update, no_update, no_update];
            }
            return [
                "mol" in result ? result.mol : no_update,
                result.notifications,
                null,  // clear the request
            ];
        },
    };
})();
