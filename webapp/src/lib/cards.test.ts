import { describe, expect, it } from "vitest";
import { humanize, orderCards } from "./cards";
import type { Card } from "../types";

const card = (word: string): Card => ({
  id: `${word}-test`,
  senseId: `${word}-test`,
  word,
  partOfSpeech: "noun",
  definition: `a ${word}`,
  categoryCode: "test",
  levelCode: "beginner",
  grammaticalGender: "common",
  translation: word,
  translationWithArticle: word,
});

describe("card utilities", () => {
  it("turns taxonomy codes into labels", () => {
    expect(humanize("power_user")).toBe("Power User");
  });

  it("orders alphabetically without mutating the source", () => {
    const source = [card("zebra"), card("apple")];
    expect(orderCards(source, "alphabetical", 1).map((item) => item.word)).toEqual(["apple", "zebra"]);
    expect(source[0].word).toBe("zebra");
  });

  it("produces a repeatable random order for a seed", () => {
    const source = [card("a"), card("b"), card("c"), card("d")];
    expect(orderCards(source, "random", 42)).toEqual(orderCards(source, "random", 42));
  });
});
