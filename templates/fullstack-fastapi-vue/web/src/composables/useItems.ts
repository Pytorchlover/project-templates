import { ref } from "vue";

import { fetchItems, type ItemRead } from "../api/client";

export function useItems() {
  const items = ref<ItemRead[]>([]);
  const loading = ref(false);
  const error = ref<string | null>(null);

  async function refresh() {
    loading.value = true;
    error.value = null;
    try {
      const result = await fetchItems();
      items.value = result.items;
    } catch (err) {
      error.value = err instanceof Error ? err.message : String(err);
    } finally {
      loading.value = false;
    }
  }

  return { items, loading, error, refresh };
}
