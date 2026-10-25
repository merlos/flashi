import { existsSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

type FlashiConfig = {
  dataDirectory: string;
};

const projectDirectory = dirname(fileURLToPath(import.meta.url));
const configPath = resolve(projectDirectory, "flashi.config.json");
const flashiConfig = JSON.parse(readFileSync(configPath, "utf8")) as FlashiConfig;
const dataDirectory = resolve(projectDirectory, flashiConfig.dataDirectory);

for (const file of ["langs.csv", "categories.csv", "levels.csv"]) {
  if (!existsSync(resolve(dataDirectory, file))) {
    throw new Error(`Configured Flashi data directory is missing ${file}: ${dataDirectory}`);
  }
}

export default defineConfig({
  base: "./",
  plugins: [react()],
  publicDir: dataDirectory,
  build: {
    outDir: "dist",
  },
  test: {
    environment: "jsdom",
    setupFiles: "./src/test/setup.ts",
    css: true,
  },
});
