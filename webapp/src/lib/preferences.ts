import type { PlayedCards, Preferences } from "../types";

const PREFERENCES_KEY = "flashi.preferences.v1";
const PLAYED_KEY = "flashi.played.v1";

export const defaultPreferences: Preferences = {
  languageId: null,
  selectedLevels: ["beginner"],
  categoryCode: null,
  viewMode: "tiles",
  studyMode: "learn",
  order: "random",
  showEnglish: false,
  showLearning: true,
  speechMode: "learning",
};

function readStorage<T>(key: string, fallback: T): T {
  try {
    const value = localStorage.getItem(key);
    return value ? (JSON.parse(value) as T) : fallback;
  } catch {
    return fallback;
  }
}

export function loadPreferences(): Preferences {
  return { ...defaultPreferences, ...readStorage<Partial<Preferences>>(PREFERENCES_KEY, {}) };
}

export function savePreferences(preferences: Preferences): void {
  try {
    localStorage.setItem(PREFERENCES_KEY, JSON.stringify(preferences));
  } catch {
    // The app remains usable when storage is unavailable.
  }
}

export function loadPlayedCards(): PlayedCards {
  return readStorage<PlayedCards>(PLAYED_KEY, {});
}

export function savePlayedCards(playedCards: PlayedCards): void {
  try {
    localStorage.setItem(PLAYED_KEY, JSON.stringify(playedCards));
  } catch {
    // The app remains usable when storage is unavailable.
  }
}
