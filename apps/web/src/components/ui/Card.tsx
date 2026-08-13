import type { ReactNode } from "react";

interface CardProps {
  className?: string;
  children: ReactNode;
}

export default function Card({ className = "", children }: CardProps) {
  return (
    <div className={`bg-card rounded-2xl shadow-sm border border-border p-6 ${className}`}>
      {children}
    </div>
  );
}
