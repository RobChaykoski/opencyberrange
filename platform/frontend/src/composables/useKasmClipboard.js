/**
 * Clipboard bridge for the embedded KasmVNC client.
 *
 * KasmVNC runs in an iframe and, when embedded, delegates the clipboard to the
 * parent window:
 *   - it posts `{ action: "clipboardrx", value }` when the remote clipboard
 *     changes (copy inside the desktop);
 *   - it accepts `{ action: "clipboardsnd", value }` to set the remote
 *     clipboard (paste into the desktop).
 *
 * The parent must validate the message source: the iframe is same-origin, but
 * unrelated frames and extensions can still post to the window.
 */
export function useKasmClipboard({ clipboardText, clipboardNotice }) {
  function handleMessage(event, frameWindow) {
    if (!frameWindow || event.source !== frameWindow) return false
    // The KasmVNC frame is same-origin; refuse anything else even if the
    // source check were bypassed by a proxy or extension.
    if (event.origin !== window.location.origin) return false
    const data = event.data || {}
    if (data.action !== "clipboardrx") return false
    const value = typeof data.value === "string" ? data.value : ""
    if (!value) return false
    clipboardText.value = value
    clipboardNotice.value = "Text received from the desktop clipboard."
    return true
  }

  function send(frameWindow, value) {
    if (!frameWindow || !value) return false
    frameWindow.postMessage({ action: "clipboardsnd", value }, window.location.origin)
    return true
  }

  return { handleMessage, send }
}
