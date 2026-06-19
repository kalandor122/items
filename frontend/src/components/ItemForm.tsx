import { useState, useEffect } from 'react';
import { X } from 'lucide-react';
import type { Category, WishlistItem } from '../types/types';
import { useCreateItem, useUpdateItem } from '../hooks/useItems';
import ScoreSlider from './ScoreSlider';
import LinkInput from './LinkInput';

interface ItemFormProps {
  categories: Category[];
  item?: WishlistItem | null;
  onClose: () => void;
}

export default function ItemForm({ categories, item, onClose }: ItemFormProps) {
  const isEdit = !!item;
  const createMutation = useCreateItem();
  const updateMutation = useUpdateItem();
  const isPending = createMutation.isPending || updateMutation.isPending;
  const isError = createMutation.isError || updateMutation.isError;

  const [title, setTitle] = useState(item?.title || '');
  const [imageUrl, setImageUrl] = useState(item?.image_url || '');
  const [price, setPrice] = useState(
    item?.price ? parseFloat(item.price) : 0
  );
  const [productUrl, setProductUrl] = useState(item?.product_url || '');
  const [needLevel, setNeedLevel] = useState(item?.need_level || 5);
  const [wantLevel, setWantLevel] = useState(item?.want_level || 5);
  const [categoryId, setCategoryId] = useState<string>(
    item?.category_id || ''
  );
  const [notes, setNotes] = useState(item?.notes || '');

  const handleLinkResult = (scrapedTitle: string, scrapedImageUrl: string) => {
    if (!title.trim()) setTitle(scrapedTitle);
    if (!imageUrl.trim()) setImageUrl(scrapedImageUrl);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;

    const data = {
      title: title.trim(),
      image_url: imageUrl.trim() || null,
      product_url: productUrl.trim() || null,
      price: price,
      need_level: needLevel,
      want_level: wantLevel,
      category_id: categoryId || null,
      notes: notes.trim() || null,
    };

    if (isEdit && item) {
      updateMutation.mutate(
        { id: item.id, data },
        { onSuccess: () => onClose() }
      );
    } else {
      createMutation.mutate(data, { onSuccess: () => onClose() });
    }
  };

  return (
    <div className="fixed inset-0 bg-black/20 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-lg w-full max-w-lg max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between p-5 border-b border-gray-100">
          <h2 className="text-lg font-semibold text-gray-900">
            {isEdit ? 'Edit Item' : 'Add Item'}
          </h2>
          <button
            onClick={onClose}
            className="p-1.5 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-5 space-y-4">
          {!isEdit && <LinkInput onResult={handleLinkResult} />}

          <div>
            <label className="text-xs text-gray-500 font-medium">
              Title <span className="text-red-400">*</span>
            </label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400"
              placeholder="What do you want?"
              autoFocus={isEdit}
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-xs text-gray-500 font-medium">
                Price ($)
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                value={price || ''}
                onChange={(e) =>
                  setPrice(parseFloat(e.target.value) || 0)
                }
                className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400"
                placeholder="0.00"
              />
            </div>
            <div>
              <label className="text-xs text-gray-500 font-medium">
                Image URL
              </label>
              <input
                type="url"
                value={imageUrl}
                onChange={(e) => setImageUrl(e.target.value)}
                className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400"
                placeholder="https://..."
              />
            </div>
          </div>

          <div>
            <label className="text-xs text-gray-500 font-medium">
              Product Link
            </label>
            <input
              type="url"
              value={productUrl}
              onChange={(e) => setProductUrl(e.target.value)}
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400"
              placeholder="https://..."
            />
          </div>

          <ScoreSlider
            label="Need Level"
            value={needLevel}
            onChange={setNeedLevel}
          />
          <ScoreSlider
            label="Want Level"
            value={wantLevel}
            onChange={setWantLevel}
          />

          <div>
            <label className="text-xs text-gray-500 font-medium">
              Category
            </label>
            <select
              value={categoryId}
              onChange={(e) => setCategoryId(e.target.value)}
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400"
            >
              <option value="">None</option>
              {categories.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-xs text-gray-500 font-medium">
              Notes
            </label>
            <textarea
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              rows={3}
              className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400 resize-none"
              placeholder="Any additional details..."
            />
          </div>

          {isError && (
            <div className="text-sm text-red-600 bg-red-50 rounded-lg px-3 py-2">
              Something went wrong. Please try again.
            </div>
          )}

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-sm text-gray-500 hover:text-gray-800 transition-colors rounded-lg hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={!title.trim() || isPending}
              className="px-5 py-2 text-sm font-medium bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isPending
                ? isEdit
                  ? 'Updating...'
                  : 'Creating...'
                : isEdit
                ? 'Update'
                : 'Create'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
