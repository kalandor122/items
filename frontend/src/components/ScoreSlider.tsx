interface ScoreSliderProps {
  label: string;
  value: number;
  onChange: (value: number) => void;
  colorClass?: string;
}

export default function ScoreSlider({
  label,
  value,
  onChange,
  colorClass = 'accent-purple-600',
}: ScoreSliderProps) {
  const getIntensity = (val: number) => {
    if (val >= 7) return 'text-purple-700 font-semibold';
    if (val >= 4) return 'text-purple-500 font-medium';
    return 'text-gray-400';
  };

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between">
        <label className="text-xs text-gray-500 font-medium">{label}</label>
        <span className={`text-sm ${getIntensity(value)}`}>
          {value}/10
        </span>
      </div>
      <input
        type="range"
        min={1}
        max={10}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className={`w-full h-2 bg-gray-200 rounded-full appearance-none cursor-pointer ${colorClass}`}
      />
      <div className="flex justify-between text-[10px] text-gray-400 px-0.5">
        <span>1</span>
        <span>5</span>
        <span>10</span>
      </div>
    </div>
  );
}
