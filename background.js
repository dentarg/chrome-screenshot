const sanitize = (s) => (s || "page").replace(/[^a-z0-9-_]+/gi, "_").slice(0, 60);

const timestamp = () => {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return (
    d.getFullYear() +
    pad(d.getMonth() + 1) +
    pad(d.getDate()) +
    "-" +
    pad(d.getHours()) +
    pad(d.getMinutes()) +
    pad(d.getSeconds())
  );
};

chrome.action.onClicked.addListener(async (tab) => {
  try {
    const dataUrl = await chrome.tabs.captureVisibleTab(tab.windowId, {
      format: "png",
    });

    let host = "page";
    try {
      host = new URL(tab.url).hostname || "page";
    } catch (_) {}

    const filename = `screenshots/${sanitize(host)}-${timestamp()}.png`;

    await chrome.downloads.download({
      url: dataUrl,
      filename,
      saveAs: false,
    });
  } catch (err) {
    console.error("Screenshot failed:", err);
  }
});
