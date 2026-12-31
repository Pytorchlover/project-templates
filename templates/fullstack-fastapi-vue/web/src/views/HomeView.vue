<script setup lang="ts">
import { onMounted } from "vue";

import ItemList from "../components/items/ItemList.vue";
import { useItems } from "../composables/useItems";

const { items, loading, error, refresh } = useItems();

onMounted(() => {
  void refresh();
});
</script>

<template>
  <main class="page">
    <header class="header">
      <h1 class="title">Items</h1>
      <button type="button" class="refresh-btn" @click="refresh">
        Refresh
      </button>
    </header>
    <p v-if="loading" class="status">Loading...</p>
    <p v-else-if="error" class="status error">{{ error }}</p>
    <ItemList v-else :items="items" />
  </main>
</template>

<style scoped>
.page {
  max-width: 820px;
  margin: 0 auto;
  padding: var(--space-lg);
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-md);
}

.title {
  margin: 0;
  font-size: var(--font-size-lg);
}

.refresh-btn {
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  color: var(--color-text);
  border-radius: var(--radius-sm);
  padding: var(--space-sm) var(--space-md);
  cursor: pointer;
}

.status {
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}

.error {
  color: var(--color-danger);
}
</style>
