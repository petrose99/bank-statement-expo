interface StatusPillProps {
  reconciled: boolean;
  warnings?: string[];
}

export default function StatusPill({ reconciled, warnings = [] }: StatusPillProps) {
  if (reconciled) {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-success/10 px-3 py-1 text-xs font-medium text-success">
        <span className="h-1.5 w-1.5 rounded-full bg-success" />
        Reconciled
      </span>
    );
  }

  if (warnings.length > 0) {
    return (
      <span
        className="inline-flex items-center gap-1 rounded-full bg-warning/10 px-3 py-1 text-xs font-medium text-warning cursor-help"
        title={warnings.join("; ")}
      >
        <span className="h-1.5 w-1.5 rounded-full bg-warning" />
        Partial
      </span>
    );
  }

  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-error/10 px-3 py-1 text-xs font-medium text-error">
      <span className="h-1.5 w-1.5 rounded-full bg-error" />
      Failed
    </span>
  );
}
