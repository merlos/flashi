import type { Card, CardOrder } from "../types";

export function humanize(code: string): string {
  return code
    .replace(/[_-]+/g, " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function seededScore(value: string, seed: number): number {
  let hash = seed | 0;
  for (let index = 0; index < value.length; index += 1) {
    hash = Math.imul(hash ^ value.charCodeAt(index), 16777619);
  }
  return hash >>> 0;
}

export function orderCards(cards: Card[], order: CardOrder, seed: number): Card[] {
  if (order === "alphabetical") {
    return [...cards].sort((left, right) => left.word.localeCompare(right.word));
  }
  return [...cards].sort((left, right) => seededScore(left.id, seed) - seededScore(right.id, seed));
}
