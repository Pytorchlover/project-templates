<script setup lang="ts">
import type { ItemRead } from "../../api/client";

defineProps<{
  items: ItemRead[];
}>();
</script>

<template>
  <ul class="item-list" data-testid="item-list">
    <li v-for="item in items" :key="item.id" class="item-card">
      <strong>{{ item.name }}</strong>
      <p class="item-summary">{{ item.summary }}</p>
    </li>
  </ul>
</template>

<style scoped>
.item-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: var(--space-sm);
}

.item-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--space-md);
}

.item-summary {
  margin: var(--space-sm) 0 0;
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}
</style>
