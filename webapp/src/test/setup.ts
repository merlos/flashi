import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

afterEach(cleanup);

const values = new Map<string, string>();
const storage: Storage = {
  get length() { return values.size; },
  clear: () => values.clear(),
  getItem: (key) => values.get(key) ?? null,
  key: (index) => [...values.keys()][index] ?? null,
  removeItem: (key) => { values.delete(key); },
  setItem: (key, value) => { values.set(key, String(value)); },
};

Object.defineProperty(globalThis, "localStorage", {
  configurable: true,
  value: storage,
});

class MockAudio extends EventTarget {
  src: string;
  paused = true;
  preload = "none";
  readyState = 0;
  currentTime = 0;

  constructor(src: string) {
    super();
    this.src = src;
  }

  play() {
    this.paused = false;
    return Promise.resolve();
  }

  pause() {
    this.paused = true;
  }

  load() {
    this.readyState = HTMLMediaElement.HAVE_ENOUGH_DATA;
    queueMicrotask(() => this.dispatchEvent(new Event("canplaythrough")));
  }
}

Object.defineProperty(globalThis, "Audio", {
  configurable: true,
  writable: true,
  value: MockAudio,
});

Object.defineProperties(globalThis.URL, {
  createObjectURL: {
    configurable: true,
    value: () => "blob:flashi-test-audio",
  },
  revokeObjectURL: {
    configurable: true,
    value: () => undefined,
  },
});
