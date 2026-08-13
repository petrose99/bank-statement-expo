interface ConfidenceBadgeProps {
  confidence: number;
  showLabel?: boolean;
}

export default function ConfidenceBadge({ confidence, showLabel = true }: ConfidenceBadgeProps) {
  const pct = Math.round(confidence * 100);
  let color: string;
  let bg: string;

  if (confidence >= 0.85) {
    color = "text-success";
    bg = "bg-success/10";
  } else if (confidence >= 0.6) {
    color = "text-warning";
    bg = "bg-warning/10";
  } else {
    color = "text-error";
    bg = "bg-error/10";
  }

  return (
    <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${color} ${bg}`}>
      <svg className="h-2 w-2" viewBox="0 0 8 8" fill="currentColor">
        <circle cx="4" cy="4" r="4" />
      </svg>
      {showLabel && `${pct}%`}
    </span>
  );
}
