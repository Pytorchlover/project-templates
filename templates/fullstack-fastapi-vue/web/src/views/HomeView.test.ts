import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";

import HomeView from "./HomeView.vue";

describe("HomeView", () => {
  it("renders items fetched from /api/v1/items", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          items: [{ id: 1, name: "alpha", summary: "golden example" }],
          total: 1,
        }),
      })
    );

    const wrapper = mount(HomeView);
    await flushPromises();

    expect(wrapper.find('[data-testid="item-list"]').text()).toContain("alpha");
    vi.unstubAllGlobals();
  });
});
