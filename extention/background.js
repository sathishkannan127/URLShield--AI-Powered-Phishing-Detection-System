// ── Your Flask API running on localhost ──────────────────────────────────────
const API_URL = "http://127.0.0.1:5000/predict";

// Simple cache so we don't call the API for the same URL twice
const cache = {};

chrome.webNavigation.onCommitted.addListener(async (details) => {
  // Only check the main page, not iframes
  if (details.frameId !== 0) return;

  const url = details.url;

  // Skip Chrome internal pages and our own blocked page
  if (
    url.startsWith("chrome://") ||
    url.startsWith("chrome-extension://") ||
    url.startsWith("about:")
  ) return;

  // Return cached result if we've seen this URL before
  if (cache[url] !== undefined) {
    if (cache[url]) redirectToBlocked(details.tabId, url);
    return;
  }

  try {
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: url })
    });

    const data = await res.json();

    // Save to cache
    cache[url] = data.is_phishing;

    if (data.is_phishing) {
      redirectToBlocked(details.tabId, url);
    }

  } catch (err) {
    // If Flask is not running, fail silently (don't block user)
    console.warn("Phishing API not reachable:", err.message);
  }
});

function redirectToBlocked(tabId, url) {
  chrome.tabs.update(tabId, {
    url: chrome.runtime.getURL("blocked.html") + "?site=" + encodeURIComponent(url)
  });
}