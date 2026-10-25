import { describe, expect, it } from "vitest";
import { parseCsv, parseDictionary } from "./data";

describe("parseCsv", () => {
  it("supports quoted commas and escaped quotes", () => {
    expect(parseCsv('id,name\nes,"Spanish, Latin America"\nfr,"Fran""çais"\n')).toEqual([
      { id: "es", name: "Spanish, Latin America" },
      { id: "fr", name: 'Fran"çais' },
    ]);
  });
});

describe("parseDictionary", () => {
  it("keeps distinct category cards and lets the latest duplicate win", () => {
    const source = [
      '{"word":"bat","category_code":"animals","level_code":"beginner","translation":"murciélago","translation_with_article":"el murciélago"}',
      '{"word":"bat","category_code":"sports","level_code":"beginner","translation":"bate","translation_with_article":"el bate"}',
      '{"word":"bat","category_code":"animals","level_code":"beginner","translation":"murciélago nuevo","translation_with_article":"el murciélago nuevo"}',
    ].join("\n");

    const cards = parseDictionary(source);
    expect(cards).toHaveLength(2);
    expect(cards[0].translation).toBe("murciélago nuevo");
    expect(cards[1].id).toBe("bat::sports::beginner");
  });

  it("reports malformed JSON with its line number", () => {
    expect(() => parseDictionary('{"word":"cat"}\nnot-json')).toThrow("line 2");
  });
});
