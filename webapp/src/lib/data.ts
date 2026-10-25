import type { Card, Catalog, Category, Language, Level } from "../types";

const dataBase = import.meta.env.BASE_URL;

function dataUrl(...parts: string[]): string {
  return `${dataBase}${parts.map(encodeURIComponent).join("/")}`;
}

export function parseCsv(source: string): Record<string, string>[] {
  const rows: string[][] = [];
  let row: string[] = [];
  let field = "";
  let quoted = false;

  for (let index = 0; index < source.length; index += 1) {
    const character = source[index];
    if (character === '"') {
      if (quoted && source[index + 1] === '"') {
        field += '"';
        index += 1;
      } else {
        quoted = !quoted;
      }
    } else if (character === "," && !quoted) {
      row.push(field);
      field = "";
    } else if ((character === "\n" || character === "\r") && !quoted) {
      if (character === "\r" && source[index + 1] === "\n") index += 1;
      row.push(field);
      if (row.some((value) => value.length > 0)) rows.push(row);
      row = [];
      field = "";
    } else {
      field += character;
    }
  }

  if (field.length > 0 || row.length > 0) {
    row.push(field);
    rows.push(row);
  }

  const [headers = [], ...values] = rows;
  return values.map((columns) =>
    Object.fromEntries(headers.map((header, index) => [header.trim(), columns[index]?.trim() ?? ""])),
  );
}

async function fetchText(path: string, label: string): Promise<string> {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Could not load ${label} (${response.status}).`);
  return response.text();
}

export async function loadCatalog(): Promise<Catalog> {
  const [languageCsv, categoryCsv, levelCsv] = await Promise.all([
    fetchText(dataUrl("langs.csv"), "languages"),
    fetchText(dataUrl("categories.csv"), "categories"),
    fetchText(dataUrl("levels.csv"), "levels"),
  ]);

  const languages = parseCsv(languageCsv).filter((row) => row.id && row.name) as Language[];
  const categories = parseCsv(categoryCsv).filter((row) => row.code) as Category[];
  const levels = parseCsv(levelCsv).filter((row) => row.code) as Level[];
  if (!languages.length || !categories.length || !levels.length) {
    throw new Error("The configured Flashi data is missing languages, categories, or levels.");
  }
  return { languages, categories, levels };
}

type DictionaryRecord = {
  word?: unknown;
  category_code?: unknown;
  level_code?: unknown;
  genre?: unknown;
  translation?: unknown;
  translation_with_article?: unknown;
};

export function parseDictionary(source: string): Card[] {
  const cards = new Map<string, Card>();
  source.split(/\r?\n/).forEach((line, index) => {
    if (!line.trim()) return;
    let record: DictionaryRecord;
    try {
      record = JSON.parse(line) as DictionaryRecord;
    } catch {
      throw new Error(`The dictionary contains invalid JSON on line ${index + 1}.`);
    }

    const word = typeof record.word === "string" ? record.word : "";
    const categoryCode = typeof record.category_code === "string" ? record.category_code : "";
    const levelCode = typeof record.level_code === "string" ? record.level_code : "";
    const translation = typeof record.translation === "string" ? record.translation : "";
    if (!word || !categoryCode || !levelCode || !translation) return;
    const id = [word, categoryCode, levelCode].join("::");
    cards.set(id, {
      id,
      word,
      categoryCode,
      levelCode,
      genre: typeof record.genre === "string" ? record.genre : "",
      translation,
      translationWithArticle:
        typeof record.translation_with_article === "string" && record.translation_with_article
          ? record.translation_with_article
          : translation,
    });
  });
  return [...cards.values()];
}

export async function loadDictionary(languageId: string): Promise<Card[]> {
  const source = await fetchText(dataUrl(languageId, "dictionary.jsonl"), `${languageId} dictionary`);
  return parseDictionary(source);
}

export function imageUrl(word: string): string {
  return dataUrl("images", `${word}.webp`);
}

export function audioUrl(languageId: string, word: string): string {
  return dataUrl(languageId, "audio", `${word}.mp3`);
}
