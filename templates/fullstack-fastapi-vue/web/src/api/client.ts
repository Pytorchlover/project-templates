import type { components } from "../generated/openapi";

export type ItemRead = components["schemas"]["ItemRead"];
export type ItemListResponse = components["schemas"]["ItemListResponse"];
export type ItemCreate = components["schemas"]["ItemCreate"];

export async function fetchItems(): Promise<ItemListResponse> {
  const resp = await fetch("/api/v1/items");
  if (!resp.ok) {
    throw new Error(`Failed to fetch items (${resp.status})`);
  }
  return (await resp.json()) as ItemListResponse;
}

export async function createItem(payload: ItemCreate): Promise<ItemRead> {
  const resp = await fetch("/api/v1/items", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!resp.ok) {
    throw new Error(`Failed to create item (${resp.status})`);
  }
  return (await resp.json()) as ItemRead;
}
