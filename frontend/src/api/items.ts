import client from './client';
import type { WishlistItem, ItemCreate, ItemUpdate, ScrapeResult } from '../types/types';

export function fetchItems(params?: {
  category_id?: string;
  purchased?: boolean;
}): Promise<WishlistItem[]> {
  return client.get('/items/', { params }).then((r) => r.data);
}

export function fetchItem(id: string): Promise<WishlistItem> {
  return client.get(`/items/${id}/`).then((r) => r.data);
}

export function createItem(data: ItemCreate): Promise<WishlistItem> {
  return client.post('/items/', data).then((r) => r.data);
}

export function updateItem(id: string, data: ItemUpdate): Promise<WishlistItem> {
  return client.patch(`/items/${id}/`, data).then((r) => r.data);
}

export function deleteItem(id: string): Promise<void> {
  return client.delete(`/items/${id}/`).then((r) => r.data);
}

export function scrapeUrl(url: string): Promise<ScrapeResult> {
  return client.post('/items/scrape/', { url }).then((r) => r.data);
}
