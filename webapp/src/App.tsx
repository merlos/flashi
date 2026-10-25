import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { humanize, orderCards } from "./lib/cards";
import { audioUrl, imageUrl, loadCatalog, loadDictionary } from "./lib/data";
import {
  loadPlayedCards,
  loadPreferences,
  savePlayedCards,
  savePreferences,
} from "./lib/preferences";
import type {
  Card,
  Catalog,
  PlayedCards,
  Preferences,
  SpeechMode,
} from "./types";

const categorySymbols: Record<string, string> = {
  animals: "🐾",
  body: "✋",
  city: "🏙",
  clothing: "👕",
  colors: "🎨",
  emotions: "😊",
  food: "🍎",
  health: "💚",
  home: "🏠",
  music: "♫",
  nature: "🌿",
  numbers: "123",
  school: "✏️",
  sports: "⚽",
  technology: "⚙",
  time: "⏰",
  travel: "🧳",
  vehicles: "🚲",
  weather: "☀",
  work: "💼",
};

const languageFlags: Record<string, string> = {
  de: "🇩🇪",
  es: "🇪🇸",
  fr: "🇫🇷",
  it: "🇮🇹",
  ja: "🇯🇵",
  ko: "🇰🇷",
  pt: "🇵🇹",
  zh: "🇨🇳",
};

const audioFileCache = new Map<string, Promise<Blob>>();

function downloadAudio(url: string): Promise<Blob> {
  const cached = audioFileCache.get(url);
  if (cached) return cached;

  const download = fetch(url).then(async (response) => {
    if (!response.ok) throw new Error("That sound file is missing or could not be played.");
    const blob = await response.blob();
    if (!blob.size) throw new Error("That sound file is empty.");
    return blob;
  }).catch((error: unknown) => {
    audioFileCache.delete(url);
    throw error;
  });
  audioFileCache.set(url, download);
  return download;
}

function Icon({ name }: { name: "cards" | "focus" | "play" | "settings" | "sparkle" | "volume" }) {
  const paths: Record<typeof name, ReactNode> = {
    cards: <><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></>,
    focus: <><rect x="5" y="3" width="14" height="18" rx="3"/><path d="M9 8h6M9 12h6M9 16h4"/></>,
    play: <path d="m9 7 8 5-8 5V7Z" />,
    settings: <><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .34 1.88l.06.06-2.83 2.83-.06-.06a1.7 1.7 0 0 0-1.88-.34 1.7 1.7 0 0 0-1.03 1.56V21h-4v-.08A1.7 1.7 0 0 0 8.95 19.4a1.7 1.7 0 0 0-1.88.34l-.06.06-2.83-2.83.06-.06A1.7 1.7 0 0 0 4.58 15 1.7 1.7 0 0 0 3 14H3v-4h.08A1.7 1.7 0 0 0 4.6 8.95a1.7 1.7 0 0 0-.34-1.88L4.2 7l2.83-2.83.06.06A1.7 1.7 0 0 0 9 4.58 1.7 1.7 0 0 0 10 3h4v.08a1.7 1.7 0 0 0 1.05 1.52 1.7 1.7 0 0 0 1.88-.34l.06-.06L19.82 7l-.06.06A1.7 1.7 0 0 0 19.42 9 1.7 1.7 0 0 0 21 10v4h-.08A1.7 1.7 0 0 0 19.4 15Z"/></>,
    sparkle: <path d="m12 2 1.3 4.4L18 8l-4.7 1.6L12 14l-1.3-4.4L6 8l4.7-1.6L12 2Zm7 11 .7 2.3L22 16l-2.3.7L19 19l-.7-2.3L16 16l2.3-.7L19 13ZM5 14l.8 2.7L8.5 18l-2.7.8L5 22l-.8-3.2-2.7-.8 2.7-1.3L5 14Z" />,
    volume: <><path d="M11 5 6 9H3v6h3l5 4V5Z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18 6a8.5 8.5 0 0 1 0 12"/></>,
  };
  return <svg className="icon" viewBox="0 0 24 24" aria-hidden="true">{paths[name]}</svg>;
}

function LoadingScreen() {
  return (
    <main className="center-screen">
      <div className="loader-orbit"><span>F</span></div>
      <h1>Gathering your cards…</h1>
    </main>
  );
}

function ErrorScreen({ message, retry }: { message: string; retry: () => void }) {
  return (
    <main className="center-screen error-screen">
      <div className="error-blob">!</div>
      <p className="eyebrow">A little hiccup</p>
      <h1>We couldn't open the card box</h1>
      <p>{message}</p>
      <button className="primary-button" onClick={retry}>Try again</button>
    </main>
  );
}

function LanguagePicker({ catalog, onSelect }: { catalog: Catalog; onSelect: (id: string) => void }) {
  const languages = catalog.languages.filter((language) => language.id !== "en");
  return (
    <main className="language-screen">
      <div className="language-decoration decoration-one">hola!</div>
      <div className="language-decoration decoration-two">bonjour!</div>
      <section className="language-panel">
        <div className="brand brand-large"><span className="brand-mark">F</span><span>flashi</span></div>
        <div className="mascot" aria-hidden="true"><span className="mascot-eye left"/><span className="mascot-eye right"/><span className="mascot-smile"/></div>
        <p className="eyebrow">Pick your next adventure</p>
        <h1>What would you like to learn?</h1>
        <p className="language-intro">Choose a language. We’ll remember it for your next visit.</p>
        <div className="language-grid">
          {languages.map((language) => (
            <button className="language-card" key={language.id} onClick={() => onSelect(language.id)}>
              <span className="language-flag" aria-hidden="true">{languageFlags[language.id] ?? "🌎"}</span>
              <span>{language.name}</span>
              <small>Start learning <span aria-hidden="true">→</span></small>
            </button>
          ))}
        </div>
        {!languages.length && <p className="empty-note">Add a non-English language to <code>langs.csv</code> to begin.</p>}
      </section>
    </main>
  );
}

type CardFaceProps = {
  card: Card;
  preferences: Preferences;
  isPlaying: boolean;
  onPlay: (card: Card) => void;
  large?: boolean;
};

function CardFace({ card, preferences, isPlaying, onPlay, large = false }: CardFaceProps) {
  const [imageFailed, setImageFailed] = useState(false);
  const play = () => {
    if (!isPlaying) onPlay(card);
  };
  return (
    <article
      className={`flash-card ${large ? "flash-card-large" : ""} ${isPlaying ? "is-playing" : ""}`}
      role="button"
      tabIndex={0}
      aria-label={`Play ${card.translation}`}
      aria-disabled={isPlaying}
      onClick={play}
      onKeyDown={(event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          play();
        }
      }}
    >
      <div className={`card-picture ${imageFailed ? "picture-fallback" : ""}`}>
        {!imageFailed ? (
          <img src={imageUrl(card.word)} alt="" draggable={false} onError={() => setImageFailed(true)} />
        ) : (
          <span aria-hidden="true">{categorySymbols[card.categoryCode] ?? "✦"}</span>
        )}
        <span className={`level-sticker level-${card.levelCode}`}>{humanize(card.levelCode)}</span>
      </div>
      <div className="card-copy">
        <div className="word-group">
          {preferences.showLearning && <h3>{card.translationWithArticle}</h3>}
          {preferences.showEnglish && <p>{humanize(card.word)}</p>}
          {!preferences.showLearning && !preferences.showEnglish && <span className="image-only-label">Picture challenge</span>}
        </div>
        {!large && (
          <span
            className={`play-button ${isPlaying ? "is-playing" : ""}`}
            aria-hidden="true"
          >
            <Icon name={isPlaying ? "volume" : "play"} />
            <span>{isPlaying ? "Playing" : "Play"}</span>
          </span>
        )}
      </div>
    </article>
  );
}

function SettingsPage({ preferences, update, onBack }: {
  preferences: Preferences;
  update: (patch: Partial<Preferences>) => void;
  onBack: () => void;
}) {
  const speechOptions: { value: SpeechMode; title: string; detail: string }[] = [
    { value: "learning", title: "Learning language", detail: "Hear the new word" },
    { value: "english", title: "English", detail: "Hear the English word" },
    { value: "both", title: "Both", detail: "New language, then English" },
  ];
  return (
    <main className="settings-page">
      <header className="settings-header">
        <button className="back-button" onClick={onBack} aria-label="Back to cards">←</button>
        <div><p className="eyebrow">Make it yours</p><h1>Card settings</h1></div>
      </header>
      <div className="settings-grid">
        <section className="setting-section">
          <div className="setting-heading"><span className="setting-icon purple"><Icon name="sparkle" /></span><div><h2>Card order</h2><p>How should your card deck be arranged?</p></div></div>
          <div className="segmented wide">
            <button className={preferences.order === "random" ? "active" : ""} onClick={() => update({ order: "random" })}>Mix them up</button>
            <button className={preferences.order === "alphabetical" ? "active" : ""} onClick={() => update({ order: "alphabetical" })}>A to Z</button>
          </div>
        </section>
        <section className="setting-section">
          <div className="setting-heading"><span className="setting-icon coral">Aa</span><div><h2>Words on cards</h2><p>Choose which names you want to see.</p></div></div>
          <label className="switch-row"><span><strong>Learning language</strong><small>Show the word you are practicing</small></span><input type="checkbox" checked={preferences.showLearning} onChange={(event) => update({ showLearning: event.target.checked })}/><i /></label>
          <label className="switch-row"><span><strong>English</strong><small>Show the English meaning too</small></span><input type="checkbox" checked={preferences.showEnglish} onChange={(event) => update({ showEnglish: event.target.checked })}/><i /></label>
        </section>
        <section className="setting-section setting-section-full">
          <div className="setting-heading"><span className="setting-icon mint"><Icon name="volume" /></span><div><h2>What should Play say?</h2><p>Choose what you hear when you tap the Play button.</p></div></div>
          <div className="speech-options">
            {speechOptions.map((option) => (
              <label className={`speech-option ${preferences.speechMode === option.value ? "selected" : ""}`} key={option.value}>
                <input type="radio" name="speech" value={option.value} checked={preferences.speechMode === option.value} onChange={() => update({ speechMode: option.value })}/>
                <span className="radio-dot"/><span><strong>{option.title}</strong><small>{option.detail}</small></span>
              </label>
            ))}
          </div>
        </section>
      </div>
      <button className="primary-button settings-done" onClick={onBack}>Save &amp; return to cards</button>
    </main>
  );
}

function Workspace({ catalog, cards, preferences, playedCards, updatePreferences, markPlayed, chooseLanguage }: {
  catalog: Catalog;
  cards: Card[];
  preferences: Preferences;
  playedCards: PlayedCards;
  updatePreferences: (patch: Partial<Preferences>) => void;
  markPlayed: (cardId: string) => void;
  chooseLanguage: () => void;
}) {
  const [categorySearch, setCategorySearch] = useState("");
  const [randomSeed, setRandomSeed] = useState(() => Date.now());
  const [focusIndex, setFocusIndex] = useState(0);
  const [playingId, setPlayingId] = useState<string | null>(null);
  const [audioError, setAudioError] = useState<string | null>(null);
  const currentAudio = useRef<HTMLAudioElement | null>(null);
  const playGeneration = useRef(0);
  const language = catalog.languages.find((item) => item.id === preferences.languageId)!;
  const played = useMemo(() => new Set(playedCards[language.id] ?? []), [playedCards, language.id]);

  const filteredCards = useMemo(() => {
    const matching = cards.filter((card) =>
      preferences.selectedLevels.includes(card.levelCode)
      && (!preferences.categoryCode || card.categoryCode === preferences.categoryCode)
      && (preferences.studyMode === "learn" || played.has(card.id)),
    );
    return orderCards(matching, preferences.order, randomSeed);
  }, [cards, played, preferences.categoryCode, preferences.order, preferences.selectedLevels, preferences.studyMode, randomSeed]);

  const sortedCategories = useMemo(() => [...catalog.categories].sort((left, right) => humanize(left.code).localeCompare(humanize(right.code))), [catalog.categories]);
  const visibleCategories = sortedCategories.filter((category) => humanize(category.code).toLocaleLowerCase().includes(categorySearch.toLocaleLowerCase()));

  useEffect(() => {
    setFocusIndex((index) => Math.min(index, Math.max(filteredCards.length - 1, 0)));
  }, [filteredCards.length]);

  useEffect(() => () => currentAudio.current?.pause(), []);

  const playClip = async (url: string, generation: number, onStarted: () => void): Promise<void> => {
    const audioFile = await downloadAudio(url);
    if (generation !== playGeneration.current) {
      throw new DOMException("Playback was replaced.", "AbortError");
    }

    const localUrl = URL.createObjectURL(audioFile);
    const audio = new Audio(localUrl);
    audio.preload = "auto";
    currentAudio.current = audio;
    try {
      if (audio.readyState < HTMLMediaElement.HAVE_ENOUGH_DATA) {
        await new Promise<void>((resolve, reject) => {
          const timeout = window.setTimeout(() => {
            cleanup();
            reject(new Error("The sound took too long to decode."));
          }, 15_000);
          const cleanup = () => {
            window.clearTimeout(timeout);
            audio.removeEventListener("canplaythrough", ready);
            audio.removeEventListener("error", failed);
          };
          const ready = () => {
            cleanup();
            resolve();
          };
          const failed = () => {
            cleanup();
            reject(new Error("That sound file could not be decoded."));
          };
          audio.addEventListener("canplaythrough", ready, { once: true });
          audio.addEventListener("error", failed, { once: true });
          audio.load();
        });
      }

      if (generation !== playGeneration.current) {
        throw new DOMException("Playback was replaced.", "AbortError");
      }

      audio.currentTime = 0;
      await new Promise<void>((resolve, reject) => {
        audio.addEventListener("ended", () => resolve(), { once: true });
        audio.addEventListener("pause", () => reject(new DOMException("Playback was replaced.", "AbortError")), { once: true });
        audio.addEventListener("error", () => reject(new Error("That sound file could not be played.")), { once: true });
        void audio.play().then(() => {
          if (generation === playGeneration.current) onStarted();
        }).catch(() => reject(new Error("Your browser could not start that sound.")));
      });
    } finally {
      URL.revokeObjectURL(localUrl);
    }
  };

  const playCard = async (card: Card) => {
    currentAudio.current?.pause();
    const generation = ++playGeneration.current;
    setPlayingId(card.id);
    setAudioError(null);
    const started = () => markPlayed(card.id);
    try {
      if (preferences.speechMode === "learning" || preferences.speechMode === "both") {
        await playClip(audioUrl(language.id, card.word), generation, started);
      }
      if (generation !== playGeneration.current) return;
      if (preferences.speechMode === "english" || preferences.speechMode === "both") {
        await playClip(audioUrl("en", card.word), generation, started);
      }
    } catch (error) {
      if (generation === playGeneration.current && (!(error instanceof DOMException) || error.name !== "AbortError")) {
        setAudioError(error instanceof Error ? error.message : "The sound could not be played.");
      }
    } finally {
      if (generation === playGeneration.current) setPlayingId(null);
    }
  };

  const toggleLevel = (code: string) => {
    const selectedLevels = preferences.selectedLevels.includes(code)
      ? preferences.selectedLevels.filter((level) => level !== code)
      : [...preferences.selectedLevels, code];
    updatePreferences({ selectedLevels });
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand"><span className="brand-mark">F</span><span>flashi</span></div>
        <div className="topbar-actions">
          <button className="language-switcher" onClick={chooseLanguage}><span>{languageFlags[language.id] ?? "🌎"}</span><span>{language.name}</span><small>change</small></button>
          <button className="icon-button" onClick={() => { window.location.hash = "settings"; }} aria-label="Card settings"><Icon name="settings" /></button>
        </div>
      </header>
      <div className="workspace">
        <aside className="category-sidebar">
          <div className="category-title"><div><p className="eyebrow">Explore</p><h2>Categories</h2></div><span>{catalog.categories.length}</span></div>
          <label className="search-box"><span aria-hidden="true">⌕</span><input value={categorySearch} onChange={(event) => setCategorySearch(event.target.value)} placeholder="Find a category" aria-label="Find a category" /></label>
          <nav className="category-list" aria-label="Card categories">
            <button className={!preferences.categoryCode ? "active" : ""} onClick={() => updatePreferences({ categoryCode: null })}><span className="category-symbol all">✦</span><span>All categories</span><small>{cards.length}</small></button>
            {visibleCategories.map((category) => {
              const count = cards.filter((card) => card.categoryCode === category.code).length;
              return <button key={category.code} className={preferences.categoryCode === category.code ? "active" : ""} onClick={() => updatePreferences({ categoryCode: category.code })}><span className="category-symbol">{categorySymbols[category.code] ?? "•"}</span><span>{humanize(category.code)}</span><small>{count}</small></button>;
            })}
          </nav>
        </aside>
        <main className="card-workspace">
          <div className="workspace-heading">
            <div><p className="eyebrow">Your card adventure</p><h1>{preferences.categoryCode ? humanize(preferences.categoryCode) : "All cards"}</h1><p>{filteredCards.length} {filteredCards.length === 1 ? "card" : "cards"} ready to explore</p></div>
            <div className="view-switcher" aria-label="Card layout">
              <button className={preferences.viewMode === "tiles" ? "active" : ""} onClick={() => updatePreferences({ viewMode: "tiles" })}><Icon name="cards"/><span>Tiles</span></button>
              <button className={preferences.viewMode === "focus" ? "active" : ""} onClick={() => updatePreferences({ viewMode: "focus" })}><Icon name="focus"/><span>One by one</span></button>
            </div>
          </div>
          <section className="filter-bar" aria-label="Card filters">
            <div className="level-filter"><strong>Levels</strong>{catalog.levels.map((level) => <button key={level.code} className={preferences.selectedLevels.includes(level.code) ? `active level-${level.code}` : ""} onClick={() => toggleLevel(level.code)} aria-pressed={preferences.selectedLevels.includes(level.code)}>{humanize(level.code)}</button>)}</div>
            <div className="study-toggle"><button className={preferences.studyMode === "learn" ? "active" : ""} onClick={() => updatePreferences({ studyMode: "learn" })}>Learn</button><button className={preferences.studyMode === "review" ? "active" : ""} onClick={() => updatePreferences({ studyMode: "review" })}>Review <span>{played.size}</span></button></div>
          </section>
          {preferences.order === "random" && filteredCards.length > 1 && <button className="shuffle-button" onClick={() => setRandomSeed(Date.now())}>↻ Shuffle cards</button>}
          {audioError && <div className="audio-alert" role="alert"><span>!</span>{audioError}<button onClick={() => setAudioError(null)} aria-label="Dismiss">×</button></div>}
          {!filteredCards.length ? (
            <div className="empty-state"><div className="empty-picture">✦</div><h2>{preferences.studyMode === "review" ? "Your review pile is waiting" : "No cards found here"}</h2><p>{preferences.studyMode === "review" ? "Play some cards in Learn mode and they’ll appear here." : "Try another category or choose more levels."}</p>{preferences.studyMode === "review" && <button className="primary-button" onClick={() => updatePreferences({ studyMode: "learn" })}>Go to Learn mode</button>}</div>
          ) : preferences.viewMode === "tiles" ? (
            <div className="card-grid">{filteredCards.map((card) => <CardFace key={card.id} card={card} preferences={preferences} isPlaying={playingId === card.id} onPlay={playCard} />)}</div>
          ) : (
            <section className="focus-view">
              <p className="card-position">Card <strong>{focusIndex + 1}</strong> of {filteredCards.length}</p>
              <CardFace key={filteredCards[focusIndex].id} card={filteredCards[focusIndex]} preferences={preferences} isPlaying={playingId === filteredCards[focusIndex].id} onPlay={playCard} large />
              <div className="focus-controls"><button onClick={() => setFocusIndex((index) => (index - 1 + filteredCards.length) % filteredCards.length)}>← <span>Previous</span></button><button className="focus-play" onClick={() => void playCard(filteredCards[focusIndex])} disabled={playingId === filteredCards[focusIndex].id}><Icon name={playingId === filteredCards[focusIndex].id ? "volume" : "play"}/> {playingId === filteredCards[focusIndex].id ? "Playing" : "Play"}</button><button onClick={() => setFocusIndex((index) => (index + 1) % filteredCards.length)}><span>Next</span> →</button></div>
            </section>
          )}
        </main>
      </div>
    </div>
  );
}

export default function App() {
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [cards, setCards] = useState<Card[]>([]);
  const [preferences, setPreferences] = useState(loadPreferences);
  const [playedCards, setPlayedCards] = useState(loadPlayedCards);
  const [loading, setLoading] = useState(true);
  const [dictionaryLoading, setDictionaryLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [route, setRoute] = useState(() => window.location.hash.replace(/^#\/?/, ""));
  const [retryCount, setRetryCount] = useState(0);

  useEffect(() => {
    const hashChanged = () => setRoute(window.location.hash.replace(/^#\/?/, ""));
    window.addEventListener("hashchange", hashChanged);
    return () => window.removeEventListener("hashchange", hashChanged);
  }, []);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    loadCatalog().then((result) => {
      if (!active) return;
      setCatalog(result);
      setPreferences((current) => {
        const languageExists = result.languages.some((language) => language.id === current.languageId && language.id !== "en");
        const availableLevels = new Set(result.levels.map((level) => level.code));
        const selectedLevels = current.selectedLevels.filter((level) => availableLevels.has(level));
        return {
          ...current,
          languageId: languageExists ? current.languageId : null,
          selectedLevels: selectedLevels.length ? selectedLevels : [result.levels[0].code],
        };
      });
    }).catch((reason: unknown) => {
      if (active) setError(reason instanceof Error ? reason.message : "Could not load Flashi data.");
    }).finally(() => {
      if (active) setLoading(false);
    });
    return () => { active = false; };
  }, [retryCount]);

  useEffect(() => {
    savePreferences(preferences);
  }, [preferences]);

  useEffect(() => {
    if (!preferences.languageId) {
      setCards([]);
      return;
    }
    let active = true;
    setDictionaryLoading(true);
    setError(null);
    loadDictionary(preferences.languageId).then((result) => {
      if (active) setCards(result);
    }).catch((reason: unknown) => {
      if (active) setError(reason instanceof Error ? reason.message : "Could not load the dictionary.");
    }).finally(() => {
      if (active) setDictionaryLoading(false);
    });
    return () => { active = false; };
  }, [preferences.languageId, retryCount]);

  const updatePreferences = (patch: Partial<Preferences>) => setPreferences((current) => ({ ...current, ...patch }));
  const markPlayed = (cardId: string) => {
    if (!preferences.languageId) return;
    setPlayedCards((current) => {
      const existing = current[preferences.languageId!] ?? [];
      if (existing.includes(cardId)) return current;
      const next = { ...current, [preferences.languageId!]: [...existing, cardId] };
      savePlayedCards(next);
      return next;
    });
  };

  if (loading || dictionaryLoading) return <LoadingScreen />;
  if (error) return <ErrorScreen message={error} retry={() => setRetryCount((count) => count + 1)} />;
  if (!catalog) return null;
  if (!preferences.languageId) return <LanguagePicker catalog={catalog} onSelect={(languageId) => updatePreferences({ languageId })} />;
  if (route === "settings") return <SettingsPage preferences={preferences} update={updatePreferences} onBack={() => { window.location.hash = ""; }} />;
  return <Workspace catalog={catalog} cards={cards} preferences={preferences} playedCards={playedCards} updatePreferences={updatePreferences} markPlayed={markPlayed} chooseLanguage={() => updatePreferences({ languageId: null, categoryCode: null })} />;
}
