import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

const SRC_DIR = path.dirname(fileURLToPath(import.meta.url));
const TOKENS_CSS = path.join(SRC_DIR, "styles", "tokens.css");
const MAX_LINES = 350;

function walk(dir: string): string[] {
  const results: string[] = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (entry.name === "generated") continue;
      results.push(...walk(full));
    } else if (/\.(vue|ts|css|scss|less)$/.test(entry.name)) {
      results.push(full);
    }
  }
  return results;
}

describe("frontend design & structure contracts", () => {
  const files = walk(SRC_DIR);

  it("keeps source files within the 350-line ceiling", () => {
    const violations = files
      .map((file) => ({
        rel: path.relative(SRC_DIR, file),
        lines: fs.readFileSync(file, "utf-8").split("\n").length,
      }))
      .filter((entry) => entry.lines > MAX_LINES);
    expect(violations).toEqual([]);
  });

  it("forbids raw hex colors outside styles/tokens.css", () => {
    const hexRe = /#[0-9a-fA-F]{3,8}\b/;
    const violations = files
      .filter((file) => file !== TOKENS_CSS)
      .filter((file) => !file.endsWith(".test.ts"))
      .filter((file) => hexRe.test(fs.readFileSync(file, "utf-8")))
      .map((file) => path.relative(SRC_DIR, file));
    expect(violations).toEqual([]);
  });

  it("forbids font sizes below 12px", () => {
    const smallFontRe = /font-size\s*:\s*([0-9]+(?:\.[0-9]+)?)px/g;
    const violations: string[] = [];
    for (const file of files) {
      if (file.endsWith(".test.ts")) continue;
      const content = fs.readFileSync(file, "utf-8");
      for (const match of content.matchAll(smallFontRe)) {
        if (Number(match[1]) < 12) {
          violations.push(`${path.relative(SRC_DIR, file)} (${match[0]})`);
        }
      }
    }
    expect(violations).toEqual([]);
  });

  it("defines :focus-visible and reduced-motion baselines in tokens.css", () => {
    const tokens = fs.readFileSync(TOKENS_CSS, "utf-8");
    expect(tokens).toMatch(/:focus-visible\b/);
    expect(tokens).toMatch(
      /@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)/
    );
  });

  it("pairs custom @keyframes animations with prefers-reduced-motion", () => {
    const violations = files
      .filter(
        (file) => file !== TOKENS_CSS && /\.(vue|css|scss|less)$/.test(file)
      )
      .filter((file) => {
        const content = fs.readFileSync(file, "utf-8");
        return (
          /@keyframes\b/.test(content) &&
          !/prefers-reduced-motion/.test(content)
        );
      })
      .map((file) => path.relative(SRC_DIR, file));
    expect(violations).toEqual([]);
  });
});
