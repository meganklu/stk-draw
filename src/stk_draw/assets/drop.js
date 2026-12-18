// Sets the "dragging-files" class on <html> while files are dragged over the
// window, so drop zones that otherwise let the mouse through (the workspace's
// dcc.Upload overlay, see styles.css) can catch the drop.
(() => {
    // Drag enter/leave fire for every element the drag crosses
    let depth = 0;

    function hasFiles(event) {
        return Array.from(event.dataTransfer?.types || []).includes("Files");
    }

    function setDragging(dragging) {
        if (!dragging) {
            depth = 0;
        }
        document.documentElement.classList.toggle("dragging-files", dragging);
    }

    window.addEventListener("dragenter", (event) => {
        if (hasFiles(event)) {
            depth += 1;
            setDragging(true);
        }
    });

    window.addEventListener("dragleave", (event) => {
        if (hasFiles(event)) {
            depth -= 1;
            if (depth <= 0) {
                setDragging(false);
            }
        }
    });

    // Capture because dcc.Upload stops the drop from reaching window otherwise
    window.addEventListener("drop", () => setDragging(false), true);
    window.addEventListener("dragend", () => setDragging(false));
})();
