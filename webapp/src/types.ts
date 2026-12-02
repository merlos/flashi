export type Language = {
  id: string;
  name: string;
};

export type Category = {
  code: string;
};

export type Level = {
  code: string;
};

export type Card = {
  id: string;
  senseId: string;
  word: string;
  partOfSpeech: string;
  definition: string;
  categoryCode: string;
  levelCode: string;
  grammaticalGender: string | null;
  translation: string;
  translationWithArticle: string;
};

export type Catalog = {
  languages: Language[];
  categories: Category[];
  levels: Level[];
};

export type ViewMode = "tiles" | "focus";
export type StudyMode = "learn" | "review";
export type CardOrder = "random" | "alphabetical";
export type SpeechMode = "learning" | "english" | "both";

export type Preferences = {
  languageId: string | null;
  selectedLevels: string[];
  categoryCode: string | null;
  viewMode: ViewMode;
  studyMode: StudyMode;
  order: CardOrder;
  showEnglish: boolean;
  showLearning: boolean;
  speechMode: SpeechMode;
};

export type PlayedCards = Record<string, string[]>;
