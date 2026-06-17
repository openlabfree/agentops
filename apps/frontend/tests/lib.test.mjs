import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { findSection, sectionMedia } from "../src/lib/sections.ts";
import { hrefFromTarget } from "../src/lib/navigation.ts";

describe("sections", () => {
  it("finds section by key", () => {
    const sections = [
      { id: "1", sectionKey: "hero", displayOrder: 1 },
      { id: "2", sectionKey: "carousel", displayOrder: 2, media: [] },
    ];
    assert.equal(findSection(sections, "carousel")?.id, "2");
  });

  it("filters media by role", () => {
    const section = {
      id: "1",
      sectionKey: "carousel",
      displayOrder: 1,
      media: [
        {
          mediaRole: "carousel_item",
          displayOrder: 1,
          media: { id: "m1", url: "https://example.com/1.jpg" },
        },
      ],
    };
    assert.equal(sectionMedia(section, "carousel_item").length, 1);
  });
});

describe("navigation", () => {
  it("builds internal route href", () => {
    assert.equal(
      hrefFromTarget({ type: "internal_route", value: "/about" }),
      "/about",
    );
  });

  it("builds mailto href", () => {
    assert.equal(
      hrefFromTarget({ type: "mailto", value: "hello@example.com" }),
      "mailto:hello@example.com",
    );
  });
});
