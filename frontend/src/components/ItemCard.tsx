import { useState } from 'react';
import {
  Pencil,
  Trash2,
  ExternalLink,
  ShoppingCart,
  ShoppingBag,
} from 'lucide-react';
import type { WishlistItem, Category } from '../types/types';
import { useUpdateItem, useDeleteItem } from '../hooks/useItems';
import ItemForm from './ItemForm';

interface ItemCardProps {
  item: WishlistItem;
  categories: Category[];
}

function ScoreBadge({ label, value }: { label: string; value: number }) {
  const getColor = (val: number) => {
    if (val >= 7) return 'text-purple-700 bg-purple-50';
    if (val >= 4) return 'text-purple-500 bg-purple-50/50';
    return 'text-gray-400 bg-gray-50';
  };

  return (
    <span
      className={`text-xs font-medium px-2 py-0.5 rounded-full ${getColor(value)}`}
    >
      {label} {value}/10
    </span>
  );
}

export default function ItemCard({ item, categories }: ItemCardProps) {
  const [showEdit, setShowEdit] = useState(false);
  const updateMutation = useUpdateItem();
  const deleteMutation = useDeleteItem();

  const handleTogglePurchased = () => {
    updateMutation.mutate({
      id: item.id,
      data: { purchased: !item.purchased },
    });
  };

  const handleDelete = () => {
    if (confirm('Delete this item? This cannot be undone.')) {
      deleteMutation.mutate(item.id);
    }
  };

  const handleImageError = (
    e: React.SyntheticEvent<HTMLImageElement>
  ) => {
    const target = e.currentTarget;
    target.style.display = 'none';
    const parent = target.parentElement;
    if (parent) {
      parent.classList.add('bg-gray-100');
      const placeholder = parent.querySelector('.image-placeholder');
      if (placeholder) placeholder.classList.remove('hidden');
    }
  };

  const priceNum = parseFloat(item.price);

  return (
    <>
      <div
        className={`bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden transition-all hover:shadow-md ${
          item.purchased ? 'opacity-60' : ''
        }`}
      >
        {/* Image */}
        <div className="relative h-40 bg-gray-50 flex items-center justify-center overflow-hidden">
          {item.image_url ? (
            <img
              src={item.image_url}
              alt={item.title}
              className="w-full h-full object-cover"
              onError={handleImageError}
            />
          ) : (
            <ShoppingCart className="text-gray-300" size={40} />
          )}
          <div className="image-placeholder hidden absolute inset-0 flex items-center justify-center">
            <ShoppingCart className="text-gray-300" size={40} />
          </div>

          {/* Purchased badge */}
          {item.purchased && (
            <div className="absolute top-2 left-2 bg-green-500 text-white text-xs font-bold px-2 py-1 rounded-full">
              Bought
            </div>
          )}
        </div>

        {/* Content */}
        <div className="p-4 space-y-3">
          <div className="flex items-start justify-between gap-2">
            <h3
              className={`text-sm font-semibold text-gray-900 line-clamp-2 ${
                item.purchased ? 'line-through' : ''
              }`}
            >
              {item.title}
            </h3>
            {priceNum > 0 && (
              <span className="text-sm font-bold text-purple-700 shrink-0">
                ${priceNum.toFixed(2)}
              </span>
            )}
          </div>

          {/* Scores */}
          <div className="flex items-center gap-2">
            <ScoreBadge label="Need" value={item.need_level} />
            <ScoreBadge label="Want" value={item.want_level} />
          </div>

          {/* Category badge */}
          <div className="flex items-center justify-between">
            {item.category ? (
              <span
                className="text-xs font-medium px-2.5 py-1 rounded-full"
                style={{
                  backgroundColor: item.category.color + '18',
                  color: item.category.color,
                }}
              >
                {item.category.name}
              </span>
            ) : (
              <span className="text-xs text-gray-400">No category</span>
            )}

            {/* Action buttons */}
            <div className="flex items-center gap-1">
              <button
                onClick={handleTogglePurchased}
                title={item.purchased ? 'Mark unbought' : 'Mark bought'}
                className={`p-1.5 rounded-lg transition-colors ${
                  item.purchased
                    ? 'text-green-600 hover:bg-green-50'
                    : 'text-gray-400 hover:text-green-600 hover:bg-green-50'
                }`}
              >
                <ShoppingBag size={16} />
              </button>
              <button
                onClick={() => setShowEdit(true)}
                className="p-1.5 text-gray-400 hover:text-purple-600 hover:bg-purple-50 rounded-lg transition-colors"
                title="Edit"
              >
                <Pencil size={16} />
              </button>
              <button
                onClick={handleDelete}
                className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                title="Delete"
              >
                <Trash2 size={16} />
              </button>
              {item.product_url && (
                <a
                  href={item.product_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="p-1.5 text-gray-400 hover:text-purple-600 hover:bg-purple-50 rounded-lg transition-colors"
                  title="Open product link"
                >
                  <ExternalLink size={16} />
                </a>
              )}
            </div>
          </div>
        </div>
      </div>

      {showEdit && (
        <ItemForm
          categories={categories}
          item={item}
          onClose={() => setShowEdit(false)}
        />
      )}
    </>
  );
}
