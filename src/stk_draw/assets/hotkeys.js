// Hold shift to select multiple.
// hotkeys-js never calls a handler bound to a lone modifier ('shift'), so
// listen to every key and check for Shift. Its default filter skips events
// from text fields (input, textarea, select, contenteditable).
hotkeys('*', {keyup: true}, function (event, handler) {
    if (event.key === 'Shift') {
        dash_clientside.set_props('select-multiple', {data: event.type === 'keydown'});
    }
});

// Delete selected vertices/edges.
hotkeys('backspace,delete', function (event, handler) {
    document.getElementById('delete-button').click();
});

// Select all vertices/edges
hotkeys('ctrl+a, cmd+a', function (event, handler){
    event.preventDefault();
    event.stopPropagation();
    document.getElementById("select-all-button").click();
});
