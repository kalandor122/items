import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  fetchItems,
  fetchItem,
  createItem,
  updateItem,
  deleteItem,
  scrapeUrl,
} from '../api/items';
import type { WishlistItem, ItemCreate, ItemUpdate } from '../types/types';

export function useItems(params?: {
  category_id?: string;
  purchased?: boolean;
}) {
  return useQuery<WishlistItem[]>({
    queryKey: ['items', params],
    queryFn: () => fetchItems(params),
  });
}

export function useItem(id: string) {
  return useQuery<WishlistItem>({
    queryKey: ['items', id],
    queryFn: () => fetchItem(id),
    enabled: !!id,
  });
}

export function useCreateItem() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ItemCreate) => createItem(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['items'] });
    },
  });
}

export function useUpdateItem() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: ItemUpdate }) =>
      updateItem(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['items'] });
    },
  });
}

export function useDeleteItem() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteItem(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['items'] });
    },
  });
}

export function useScrapeUrl() {
  return useMutation({
    mutationFn: (url: string) => scrapeUrl(url),
  });
}
