export interface Category {
  id: string;
  name: string;
  color: string;
  created_at: string;
}

export interface WishlistItem {
  id: string;
  title: string;
  image_url: string | null;
  product_url: string | null;
  price: string;
  need_level: number;
  want_level: number;
  category_id: string | null;
  notes: string | null;
  purchased: boolean;
  created_at: string;
  updated_at: string;
  category: Category | null;
}

export interface ItemCreate {
  title: string;
  image_url?: string | null;
  product_url?: string | null;
  price?: number;
  need_level?: number;
  want_level?: number;
  category_id?: string | null;
  notes?: string | null;
}

export interface ItemUpdate {
  title?: string;
  image_url?: string | null;
  product_url?: string | null;
  price?: number;
  need_level?: number;
  want_level?: number;
  category_id?: string | null;
  notes?: string | null;
  purchased?: boolean;
}

export interface ScrapeResult {
  title: string | null;
  image_url: string | null;
  error: string | null;
}

export interface HaulItem {
  item: WishlistItem;
  score: number;
}

export interface HaulResult {
  items: HaulItem[];
  total_price: string;
  total_score: number;
  remaining_budget: string;
}
