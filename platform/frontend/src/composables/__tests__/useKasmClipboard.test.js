import { describe, expect, it, vi } from "vitest";
import { ref } from "vue";
import { useKasmClipboard } from "../useKasmClipboard";

function setup() {
  const clipboardText = ref("");
  const clipboardNotice = ref("");
  const clipboard = useKasmClipboard({ clipboardText, clipboardNotice });
  return { clipboard, clipboardText, clipboardNotice };
}

describe("useKasmClipboard", () => {
  it("accepts clipboard text only from the desktop frame", () => {
    const { clipboard, clipboardText, clipboardNotice } = setup();
    const frame = { postMessage: vi.fn() };
    const other = { postMessage: vi.fn() };

    expect(
      clipboard.handleMessage(
        { source: other, data: { action: "clipboardrx", value: "spoofed" } },
        frame,
      ),
    ).toBe(false);
    expect(clipboardText.value).toBe("");

    expect(
      clipboard.handleMessage(
        { source: frame, origin: "https://evil.example", data: { action: "clipboardrx", value: "spoofed origin" } },
        frame,
      ),
    ).toBe(false);
    expect(clipboardText.value).toBe("");

    expect(
      clipboard.handleMessage(
        { source: frame, origin: window.location.origin, data: { action: "clipboardrx", value: "OCR{from_desktop}" } },
        frame,
      ),
    ).toBe(true);
    expect(clipboardText.value).toBe("OCR{from_desktop}");
    expect(clipboardNotice.value).toMatch(/desktop clipboard/);
  });

  it("ignores other actions and empty values", () => {
    const { clipboard, clipboardText } = setup();
    const frame = { postMessage: vi.fn() };

    expect(
      clipboard.handleMessage({ source: frame, data: { action: "control_open" } }, frame),
    ).toBe(false);
    expect(
      clipboard.handleMessage(
        { source: frame, data: { action: "clipboardrx", value: "" } },
        frame,
      ),
    ).toBe(false);
    expect(clipboardText.value).toBe("");
  });

  it("sends text to the desktop with the expected action", () => {
    const { clipboard } = setup();
    const frame = { postMessage: vi.fn() };

    expect(clipboard.send(frame, "echo hello")).toBe(true);
    expect(frame.postMessage).toHaveBeenCalledWith(
      { action: "clipboardsnd", value: "echo hello" },
      window.location.origin,
    );
    expect(clipboard.send(null, "x")).toBe(false);
    expect(clipboard.send(frame, "")).toBe(false);
  });
});
