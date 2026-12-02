import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";

const files: Record<string, string> = {
  "langs.csv": "id,name\nen,English\nes,Español\n",
  "categories.csv": "code\nanimals\nfood\n",
  "levels.csv": "code\nbeginner\nintermediate\n",
  "es/dictionary.jsonl": [
    '{"sense_id":"cat-animal","word":"cat","part_of_speech":"noun","definition":"a small feline","category_code":"animals","level_code":"beginner","grammatical_gender":"masculine","translation":"gato","translation_with_article":"el gato"}',
    '{"sense_id":"dog-animal","word":"dog","part_of_speech":"noun","definition":"a domesticated canine","category_code":"animals","level_code":"intermediate","grammatical_gender":"masculine","translation":"perro","translation_with_article":"el perro"}',
    '{"sense_id":"apple-food","word":"apple","part_of_speech":"noun","definition":"a round fruit","category_code":"food","level_code":"beginner","grammatical_gender":"feminine","translation":"manzana","translation_with_article":"la manzana"}',
  ].join("\n"),
};

function requestedFile(input: RequestInfo | URL): string {
  const raw = typeof input === "string" ? input : input instanceof URL ? input.href : input.url;
  return raw.replace(/^.*?\//, "").replace(/^\.\//, "");
}

describe("App", () => {
  beforeEach(() => {
    localStorage.clear();
    window.location.hash = "";
    vi.stubGlobal("fetch", vi.fn(async (input: RequestInfo | URL) => {
      const path = requestedFile(input);
      if (path.endsWith(".mp3")) {
        return new Response(new Blob(["mock audio"], { type: "audio/mpeg" }), { status: 200 });
      }
      const content = files[path];
      return new Response(content ?? "", { status: content === undefined ? 404 : 200 });
    }));
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("chooses and remembers a learning language", async () => {
    const user = userEvent.setup();
    render(<App />);
    await user.click(await screen.findByRole("button", { name: /Español/ }));
    expect(await screen.findByText("la manzana")).toBeInTheDocument();
    expect(JSON.parse(localStorage.getItem("flashi.preferences.v1") ?? "{}").languageId).toBe("es");
  });

  it("filters by categories and multiple levels", async () => {
    localStorage.setItem("flashi.preferences.v1", JSON.stringify({ languageId: "es", selectedLevels: ["beginner"] }));
    const user = userEvent.setup();
    render(<App />);
    expect(await screen.findByText("el gato")).toBeInTheDocument();
    expect(screen.queryByText("el perro")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Intermediate" }));
    expect(await screen.findByText("el perro")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Animals 2/ }));
    expect(screen.queryByText("la manzana")).not.toBeInTheDocument();
  });

  it("adds a card to Review after its audio starts", async () => {
    localStorage.setItem("flashi.preferences.v1", JSON.stringify({ languageId: "es", selectedLevels: ["beginner"] }));
    const user = userEvent.setup();
    render(<App />);
    await screen.findByText("el gato");
    await user.click(screen.getByRole("button", { name: "Play gato" }));
    await waitFor(() => expect(screen.getByRole("button", { name: /Review 1/ })).toBeInTheDocument());
    await user.click(screen.getByRole("button", { name: /Review 1/ }));
    expect(screen.getByText("el gato")).toBeInTheDocument();
    expect(screen.queryByText("la manzana")).not.toBeInTheDocument();
  });

  it("does not start native image dragging from a card", async () => {
    localStorage.setItem("flashi.preferences.v1", JSON.stringify({ languageId: "es", selectedLevels: ["beginner"] }));
    render(<App />);

    const card = await screen.findByRole("button", { name: "Play gato" });
    expect(card.querySelector("img")).toHaveAttribute("draggable", "false");
  });

  it("shows only the English word when English is enabled", async () => {
    localStorage.setItem("flashi.preferences.v1", JSON.stringify({ languageId: "es", selectedLevels: ["beginner"], showEnglish: true }));
    render(<App />);

    expect(await screen.findByText("Cat")).toBeInTheDocument();
    expect(screen.getByText("Apple")).toBeInTheDocument();
    expect(screen.queryByText(/a small feline/)).not.toBeInTheDocument();
    expect(screen.queryByText(/a round fruit/)).not.toBeInTheDocument();
  });

  it("persists card settings", async () => {
    localStorage.setItem("flashi.preferences.v1", JSON.stringify({ languageId: "es", selectedLevels: ["beginner"] }));
    const user = userEvent.setup();
    render(<App />);
    await screen.findByText("la manzana");
    await user.click(screen.getByRole("button", { name: "Card settings" }));
    await user.click(await screen.findByText("A to Z"));
    await user.click(screen.getByRole("checkbox", { name: /English Show the English word too/ }));
    await waitFor(() => {
      const saved = JSON.parse(localStorage.getItem("flashi.preferences.v1") ?? "{}");
      expect(saved.order).toBe("alphabetical");
      expect(saved.showEnglish).toBe(true);
    });
  });
});
