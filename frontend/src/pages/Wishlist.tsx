import { useState, useMemo } from 'react';
import { Plus, Gift } from 'lucide-react';
import { useItems } from '../hooks/useItems';
import { useCategories } from '../hooks/useCategories';
import ItemCard from '../components/ItemCard';
import ItemForm from '../components/ItemForm';
import CategoryFilter from '../components/CategoryFilter';

export default function Wishlist() {
  const [showForm, setShowForm] = useState(false);
  const [selectedCategoryId, setSelectedCategoryId] = useState('');
  const [showPurchased, setShowPurchased] = useState(false);

  const { data: items, isLoading: itemsLoading, isError: itemsError } = useItems({
    purchased: showPurchased ? undefined : undefined,
  });
  const { data: categories = [], isLoading: catsLoading } = useCategories();

  const filteredItems = useMemo(() => {
    if (!items) return [];
    let result = [...items];

    if (selectedCategoryId) {
      result = result.filter((item) => item.category_id === selectedCategoryId);
    }

    if (!showPurchased) {
      result = result.filter((item) => !item.purchased);
    }

    return result;
  }, [items, selectedCategoryId, showPurchased]);

  const loading = itemsLoading || catsLoading;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Wishlist</h1>
          <p className="text-gray-500 mt-1">
            Track items you want and let the haul builder optimize your budget.
          </p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="flex items-center justify-center gap-2 px-5 py-2.5 bg-purple-600 hover:bg-purple-700 text-white rounded-lg shadow-sm transition-colors font-medium"
        >
          <Plus size={20} />
          <span>Add Item</span>
        </button>
      </div>

      {/* Category Filter */}
      <CategoryFilter
        categories={categories}
        selectedCategoryId={selectedCategoryId}
        onSelectCategory={setSelectedCategoryId}
        showPurchased={showPurchased}
        onTogglePurchased={() => setShowPurchased(!showPurchased)}
      />

      {/* Loading state */}
      {loading && (
        <div className="flex items-center justify-center py-20">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-purple-600" />
        </div>
      )}

      {/* Error state */}
      {itemsError && (
        <div className="bg-red-50 border border-red-100 rounded-xl p-6 text-center">
          <p className="text-red-600 text-sm">
            Failed to load items. Please try again.
          </p>
        </div>
      )}

      {/* Empty state */}
      {!loading && !itemsError && filteredItems.length === 0 && (
        <div className="bg-white rounded-xl border-2 border-dashed border-gray-200 p-12 text-center">
          <Gift size={48} className="text-gray-300 mx-auto mb-4" />
          <p className="text-lg font-medium text-gray-500">No items yet</p>
          <p className="text-sm text-gray-400 mt-1 mb-4">
            Start building your wishlist by adding items you want.
          </p>
          <button
            onClick={() => setShowForm(true)}
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
          >
            <Plus size={16} />
            Add Your First Item
          </button>
        </div>
      )}

      {/* Items grid */}
      {!loading && !itemsError && filteredItems.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {filteredItems.map((item) => (
            <ItemCard key={item.id} item={item} categories={categories} />
          ))}
        </div>
      )}

      {/* Item Form Modal */}
      {showForm && (
        <ItemForm
          categories={categories}
          onClose={() => setShowForm(false)}
        />
      )}
    </div>
  );
}
