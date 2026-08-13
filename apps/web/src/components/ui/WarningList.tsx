import type { FieldWarning } from "@shared/types";

interface WarningListProps {
  warnings: FieldWarning[];
}

const severityStyles: Record<string, { border: string; bg: string; icon: string }> = {
  error: { border: "border-error/30", bg: "bg-error/5", icon: "text-error" },
  warning: { border: "border-warning/30", bg: "bg-warning/5", icon: "text-warning" },
  info: { border: "border-primary/30", bg: "bg-primary/5", icon: "text-primary" },
};

export default function WarningList({ warnings }: WarningListProps) {
  if (warnings.length === 0) return null;

  const grouped = {
    error: warnings.filter((w) => w.severity === "error"),
    warning: warnings.filter((w) => w.severity === "warning"),
    info: warnings.filter((w) => w.severity === "info"),
  };

  return (
    <div className="space-y-3">
      {(["error", "warning", "info"] as const).map((severity) => {
        const items = grouped[severity];
        if (items.length === 0) return null;
        const styles = severityStyles[severity];
        return (
          <div key={severity} className={`rounded-lg border ${styles.border} ${styles.bg} p-4`}>
            <h4 className={`text-sm font-medium ${styles.icon} mb-2 capitalize`}>
              {severity === "error" ? "Errors" : severity === "warning" ? "Warnings" : "Info"}
            </h4>
            <ul className="list-disc pl-5 space-y-1 text-sm text-zinc-600">
              {items.map((w, i) => (
                <li key={i}>
                  <span className="font-medium">{w.field}</span>: {w.issue}
                </li>
              ))}
            </ul>
          </div>
        );
      })}
    </div>
  );
}
