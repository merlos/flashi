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
  it("keeps distinct senses and lets the latest duplicate win", () => {
    const source = [
      '{"sense_id":"bat-animal","word":"bat","part_of_speech":"noun","definition":"a flying mammal","category_code":"animals","level_code":"beginner","translation":"murciélago","translation_with_article":"el murciélago"}',
      '{"sense_id":"bat-sports","word":"bat","part_of_speech":"noun","definition":"an implement for hitting a ball","category_code":"sports","level_code":"beginner","translation":"bate","translation_with_article":"el bate"}',
      '{"sense_id":"bat-animal","word":"bat","part_of_speech":"noun","definition":"a flying mammal","category_code":"animals","level_code":"beginner","translation":"murciélago nuevo","translation_with_article":"el murciélago nuevo"}',
    ].join("\n");

    const cards = parseDictionary(source);
    expect(cards).toHaveLength(2);
    expect(cards[0].translation).toBe("murciélago nuevo");
    expect(cards[1].id).toBe("bat-sports");
  });

  it("falls back to the translation when an article is not applicable", () => {
    const cards = parseDictionary('{"sense_id":"sing-perform","word":"sing","part_of_speech":"verb","definition":"produce music with the voice","category_code":"music","level_code":"beginner","translation":"cantar","translation_with_article":null}');
    expect(cards[0].translationWithArticle).toBe("cantar");
  });

  it("reports malformed JSON with its line number", () => {
    expect(() => parseDictionary('{"word":"cat"}\nnot-json')).toThrow("line 2");
  });
});
