import { ListFilter, Eye, EyeOff } from 'lucide-react';
import type { Category } from '../types/types';

interface CategoryFilterProps {
  categories: Category[];
  selectedCategoryId: string;
  onSelectCategory: (id: string) => void;
  showPurchased: boolean;
  onTogglePurchased: () => void;
}

export default function CategoryFilter({
  categories,
  selectedCategoryId,
  onSelectCategory,
  showPurchased,
  onTogglePurchased,
}: CategoryFilterProps) {
  return (
    <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
      <div className="flex items-center gap-2 flex-wrap">
        <ListFilter size={16} className="text-gray-400 shrink-0" />
        <button
          onClick={() => onSelectCategory('')}
          className={`text-xs font-medium px-3 py-1.5 rounded-full transition-colors ${
            selectedCategoryId === ''
              ? 'bg-purple-600 text-white'
              : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-50'
          }`}
        >
          All
        </button>
        {categories.map((cat) => (
          <button
            key={cat.id}
            onClick={() => onSelectCategory(cat.id)}
            className="text-xs font-medium px-3 py-1.5 rounded-full transition-colors"
            style={
              selectedCategoryId === cat.id
                ? {
                    backgroundColor: cat.color,
                    color: '#ffffff',
                  }
                : {
                    backgroundColor: cat.color + '18',
                    color: cat.color,
                    borderColor: cat.color + '40',
                    borderWidth: '1px',
                    borderStyle: 'solid',
                  }
            }
          >
            {cat.name}
          </button>
        ))}
      </div>

      <button
        onClick={onTogglePurchased}
        className={`flex items-center gap-1.5 text-xs font-medium px-3 py-1.5 rounded-lg transition-colors ${
          showPurchased
            ? 'bg-purple-50 text-purple-700'
            : 'bg-white text-gray-500 border border-gray-200 hover:bg-gray-50'
        }`}
      >
        {showPurchased ? (
          <>
            <Eye size={14} />
            All Items
          </>
        ) : (
          <>
            <EyeOff size={14} />
            Hide Bought
          </>
        )}
      </button>
    </div>
  );
}
