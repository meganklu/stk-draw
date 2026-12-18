THEME = {
    "primaryColor": "blue",
    "colors": {
        # https://coolors.co/d4e1e8-a8c5d4-94b7ca-7fa8bf-6a99b5-548aab-3e7ca1-286e97-14608b-00517f
        "blue": [
            "#D4E1E8", # trg
            "#A8C5D4", # trg
            "#94B7CA",
            "#7FA8BF", # trg
            "#6A99B5",
            "#548AAB", # trg
            "#3E7CA1",
            "#286E97", # trg
            "#14608B",
            "#00517F", # trg
        ],
        # https://coolors.co/eee3f0-dccae3-d3bddd-cab0d7-c1a2cf-b894c7-af87c1-a67aba-9f6cb4-975eae
        "purple": [
            "#EEE3F0", # trg
            "#DCCAE3", # trg
            "#D3BDDD",
            "#CAB0D7", # trg
            "#C1A2CF",
            "#B894C7", # trg
            "#AF87C1",
            "#A67ABA", # trg
            "#9F6CB4",
            "#975EAE", # trg
        ],
        # https://coolors.co/ffe8d7-ffd4b0-ffca9d-ffbf8a-ffb577-ffab63-ffa14f-ff973a-ff8d27-ff8214
        "orange": [
            "#FFE8D7", # trg
            "#FFD4B0", # trg
            "#FFCA9D",
            "#FFBF8A", # trg
            "#FFB577",
            "#FFAB63", # trg
            "#FFA14F",
            "#FF973A", # trg
            "#FF8D27",
            "#FF8214", # trg
        ],
        # https://coolors.co/e3f3ee-cae6de-bde0d7-b0d9cf-a2d3c7-94ccbf-87c6b8-7abfb0-6cb9a9-5eb3a1
        "teal": [
            "#E3F3EE", # trg
            "#CAE6DE", # trg
            "#BDE0D7",
            "#B0D9CF", # trg
            "#A2D3C7",
            "#94CCBF", # trg
            "#87C6B8",
            "#7ABFB0", # trg
            "#6CB9A9",
            "#5EB3A1", # trg
        ],
    },
    "defaultRadius": "sm",
    "fontFamily": "Ubuntu Sans, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif, Apple Color Emoji, Segoe UI Emoji",
    "fontFamilyMonospace": "Ubuntu Mono, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, Liberation Mono, Courier New, monospace",
    "headings": {
        "fontFamily": "Ubuntu Sans, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif, Apple Color Emoji, Segoe UI Emoji",
    },
    "components": {
        "Modal": {
            "defaultProps": {
                "closeButtonProps": {"aria-label": "Close"},
            },
            # modal widths for size="xs" | "sm" | "md" | "lg" | "xl" (overrides Mantine's defaults)
            # each step is 1.25–1.5x the previous one
            "styles": {
                "root": {
                    "--modal-size-xs": "400px",
                    "--modal-size-sm": "512px",
                    "--modal-size-md": "640px",
                    "--modal-size-lg": "800px",
                    "--modal-size-xl": "1200px",
                },
            },
        },
        "Tooltip": {
            "defaultProps": {
                # tooltips active for touchscreen devices
                "events": {"hover": True, "focus": True, "touch": True},
            },
        },
    },
}
