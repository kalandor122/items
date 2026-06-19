import { useState } from 'react';
import { Link, Loader2, AlertCircle } from 'lucide-react';
import { useScrapeUrl } from '../hooks/useItems';

interface LinkInputProps {
  onResult: (title: string, imageUrl: string) => void;
}

export default function LinkInput({ onResult }: LinkInputProps) {
  const [url, setUrl] = useState('');
  const scrapeMutation = useScrapeUrl();

  const handleFetch = async () => {
    if (!url.trim()) return;
    const result = await scrapeMutation.mutateAsync(url.trim());
    if (result.title && result.image_url) {
      onResult(result.title, result.image_url);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleFetch();
    }
  };

  return (
    <div className="space-y-2">
      <label className="text-xs text-gray-500 font-medium">Product Link</label>
      <div className="flex gap-2">
        <div className="flex-1 relative">
          <Link
            size={14}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
          />
          <input
            type="url"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="https://aliexpress.com/... or https://amazon.com/..."
            className="w-full pl-9 pr-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400"
          />
        </div>
        <button
          type="button"
          onClick={handleFetch}
          disabled={!url.trim() || scrapeMutation.isPending}
          className="px-4 py-2 text-sm font-medium bg-purple-50 text-purple-700 rounded-lg hover:bg-purple-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-1.5 shrink-0"
        >
          {scrapeMutation.isPending ? (
            <>
              <Loader2 size={14} className="animate-spin" />
              Fetching...
            </>
          ) : (
            'Fetch Info'
          )}
        </button>
      </div>
      {scrapeMutation.isError && (
        <div className="flex items-center gap-1.5 text-xs text-red-600">
          <AlertCircle size={12} />
          Could not fetch product info. Please enter details manually.
        </div>
      )}
      {scrapeMutation.data?.error && (
        <div className="flex items-center gap-1.5 text-xs text-amber-600">
          <AlertCircle size={12} />
          {scrapeMutation.data.error}
        </div>
      )}
    </div>
  );
}
