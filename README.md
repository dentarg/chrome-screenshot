# Snap Screenshot

A minimal Chrome extension that captures the visible area of the current tab
when the toolbar button is clicked and saves it as a PNG.

## Install (unpacked)

1. Open `chrome://extensions`.
2. Enable **Developer mode** (top right).
3. Click **Load unpacked** and select this directory.
4. Pin the extension and click its icon on any tab.

Screenshots land in your downloads folder under `screenshots/`, named
`<hostname>-<YYYYMMDD-HHMMSS>.png`.

## Files

- `manifest.json` — MV3 manifest (permissions: `activeTab`, `downloads`).
- `background.js` — service worker; calls `chrome.tabs.captureVisibleTab`
  and triggers a download.
- `icons/` — 16/32/48/128 px PNGs.
- `generate_icons.py` — regenerates the icon set with Pillow.

## Notes

- Captures only the visible viewport (Chrome API limitation). Full-page
  capture would require scrolling + stitching.
- Works on regular `http(s)` pages. Chrome restricts capture on
  `chrome://`, the Web Store, and other privileged pages.
