import { useState } from 'react';
import {
  Calculator,
  DollarSign,
  Loader2,
  ShoppingCart,
  Package,
} from 'lucide-react';
import { useHaulBuilder } from '../hooks/useHaul';
import type { HaulResult } from '../types/types';

export default function HaulBuilder() {
  const [budget, setBudget] = useState('');
  const haulMutation = useHaulBuilder();
  const [result, setResult] = useState<HaulResult | null>(null);

  const handleOptimize = (e: React.FormEvent) => {
    e.preventDefault();
    const budgetNum = parseFloat(budget);
    if (isNaN(budgetNum) || budgetNum <= 0) return;

    haulMutation.mutate(budgetNum, {
      onSuccess: (data) => {
        setResult(data);
      },
    });
  };

  const getScoreColor = (score: number) => {
    if (score >= 20) return 'text-purple-700';
    if (score >= 14) return 'text-purple-500';
    return 'text-gray-400';
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Haul Builder</h1>
        <p className="text-gray-500 mt-1">
          Enter your budget and we'll optimize the best items to buy based on
          need and want levels.
        </p>
      </div>

      {/* Budget Form */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
        <form onSubmit={handleOptimize} className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1">
            <label className="text-xs text-gray-500 font-medium mb-1.5 block">
              Your Budget
            </label>
            <div className="relative">
              <DollarSign
                size={16}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
              />
              <input
                type="number"
                step="0.01"
                min="0"
                value={budget}
                onChange={(e) => setBudget(e.target.value)}
                placeholder="0.00"
                className="w-full pl-9 pr-4 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400"
                required
              />
            </div>
          </div>
          <div className="flex items-end">
            <button
              type="submit"
              disabled={
                !budget ||
                parseFloat(budget) <= 0 ||
                haulMutation.isPending
              }
              className="w-full sm:w-auto flex items-center justify-center gap-2 px-6 py-2.5 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium text-sm"
            >
              <Calculator size={18} />
              Optimize
            </button>
          </div>
        </form>
      </div>

      {/* Loading state */}
      {haulMutation.isPending && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-12 flex flex-col items-center justify-center gap-4">
          <Loader2 size={36} className="animate-spin text-purple-600" />
          <p className="text-gray-500 text-sm">
            Computing optimal haul for ${parseFloat(budget).toFixed(2)}...
          </p>
        </div>
      )}

      {/* Error state */}
      {haulMutation.isError && (
        <div className="bg-red-50 border border-red-100 rounded-xl p-6 text-center">
          <p className="text-red-600 text-sm">
            {haulMutation.error?.message ||
              'Failed to compute haul. Please try again.'}
          </p>
        </div>
      )}

      {/* Empty result */}
      {result && result.items.length === 0 && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-12 text-center">
          <ShoppingCart size={48} className="text-gray-300 mx-auto mb-4" />
          <p className="text-lg font-medium text-gray-500">
            No items fit within this budget
          </p>
          <p className="text-sm text-gray-400 mt-1">
            Try increasing your budget or adding more affordable items.
          </p>
        </div>
      )}

      {/* Results */}
      {result && result.items.length > 0 && (
        <>
          {/* Summary card */}
          <div className="bg-purple-600 rounded-xl p-6 text-white grid grid-cols-3 gap-6">
            <div className="text-center">
              <p className="text-2xl font-bold">{result.items.length}</p>
              <p className="text-sm text-purple-200 mt-0.5">Items Selected</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold">
                ${parseFloat(result.total_price).toFixed(2)}
              </p>
              <p className="text-sm text-purple-200 mt-0.5">Total Spent</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold">
                ${parseFloat(result.remaining_budget).toFixed(2)}
              </p>
              <p className="text-sm text-purple-200 mt-0.5">
                Remaining Budget
              </p>
            </div>
          </div>

          {/* Selected items grid */}
          <div>
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Recommended Haul
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {result.items.map((haulItem) => (
                <div
                  key={haulItem.item.id}
                  className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden transition-all hover:shadow-md"
                >
                  <div className="relative h-36 bg-gray-50 flex items-center justify-center overflow-hidden">
                    {haulItem.item.image_url ? (
                      <img
                        src={haulItem.item.image_url}
                        alt={haulItem.item.title}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <Package className="text-gray-300" size={32} />
                    )}
                  </div>
                  <div className="p-4 space-y-2">
                    <h3 className="text-sm font-semibold text-gray-900 line-clamp-2">
                      {haulItem.item.title}
                    </h3>
                    <div className="flex items-center justify-between">
                      <span className="text-lg font-bold text-purple-700">
                        ${parseFloat(haulItem.item.price).toFixed(2)}
                      </span>
                      <span
                        className={`text-xs font-medium ${getScoreColor(haulItem.score)}`}
                      >
                        Score: {haulItem.score.toFixed(1)}
                      </span>
                    </div>
                    <div className="flex items-center gap-2 text-xs text-gray-500">
                      <span>Need: {haulItem.item.need_level}/10</span>
                      <span>·</span>
                      <span>Want: {haulItem.item.want_level}/10</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
