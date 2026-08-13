"use client";

import { useState, useEffect } from "react";
import Dropzone from "@/components/ui/Dropzone";
import Button from "@/components/ui/Button";
import Input from "@/components/ui/Input";
import Badge from "@/components/ui/Badge";

interface Conversion {
  id: string;
  filename: string;
  bank: string | null;
  status: string;
  extractionMethod: string | null;
  overallConfidence: number | null;
  createdAt: string;
}

export default function DashboardPage() {
  const [file, setFile] = useState<File | null>(null);
  const [password, setPassword] = useState("");
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [conversions, setConversions] = useState<Conversion[]>([]);
  const [usage, setUsage] = useState<{ used: number; limit: number } | null>(null);

  async function fetchConversions() {
    const res = await fetch("/api/convert");
    if (res.ok) {
      const data = await res.json();
      setConversions(data.conversions ?? []);
      if (data.usage) setUsage(data.usage);
    }
  }

  useEffect(() => {
    fetchConversions();
  }, []);

  async function handleUpload() {
    if (!file) return;
    setUploading(true);
    setError("");

    const formData = new FormData();
    formData.append("file", file);
    if (password) formData.append("password", password);

    const res = await fetch("/api/convert", { method: "POST", body: formData });
    const data = await res.json();
    setUploading(false);

    if (!res.ok) {
      setError(data.error || "Conversion failed.");
      return;
    }

    setFile(null);
    setPassword("");

    if (data.needsReview) {
      window.location.href = `/dashboard/convert/${data.id}/review`;
      return;
    }

    fetchConversions();
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-10">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        {usage && (
          <div className="text-sm text-zinc-500">
            <span className="font-medium text-zinc-800">{usage.used}</span> of{" "}
            <span className="font-medium text-zinc-800">{usage.limit === Infinity ? "Unlimited" : usage.limit}</span>{" "}
            pages used this month
            <div className="mt-1 h-2 w-48 rounded-full bg-muted overflow-hidden">
              <div
                className="h-full rounded-full bg-primary transition-all"
                style={{ width: `${Math.min((usage.used / (usage.limit || 1)) * 100, 100)}%` }}
              />
            </div>
          </div>
        )}
      </div>

      <div className="space-y-4 mb-10">
        <Dropzone onFile={setFile} disabled={uploading} />
        {file && (
          <p className="text-sm text-zinc-600">
            Selected: <span className="font-medium">{file.name}</span>
          </p>
        )}
        <Input
          label="Password (optional, for encrypted PDFs)"
          type="password"
          placeholder="Leave blank if not encrypted"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        {error && <p className="text-sm text-error">{error}</p>}
        <Button onClick={handleUpload} loading={uploading} disabled={!file}>
          Upload & Convert
        </Button>
      </div>

      <h2 className="text-lg font-semibold mb-4">Recent conversions</h2>
      {conversions.length === 0 ? (
        <p className="text-sm text-zinc-400">No conversions yet. Upload a statement to get started.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border text-left">
                <th className="pb-3 font-medium">File</th>
                <th className="pb-3 font-medium">Bank</th>
                <th className="pb-3 font-medium">Status</th>
                <th className="pb-3 font-medium">Date</th>
                <th className="pb-3 font-medium" />
              </tr>
            </thead>
            <tbody>
              {conversions.map((c) => (
                <tr key={c.id} className="border-b border-border">
                  <td className="py-3">{c.filename}</td>
                  <td className="py-3">{c.bank ?? "Unknown"}</td>
                  <td className="py-3">
                    <Badge variant={c.status === "completed" ? "success" : c.status === "failed" ? "error" : "warning"}>
                      {c.status}
                    </Badge>
                  </td>
                  <td className="py-3 text-zinc-400">{new Date(c.createdAt).toLocaleDateString()}</td>
                  <td className="py-3">
                    {c.status === "completed" && (
                      <a href={`/dashboard/convert/${c.id}`} className="text-primary text-sm hover:underline">
                        View
                      </a>
                    )}
                    {c.status === "review" && (
                      <a href={`/dashboard/convert/${c.id}/review`} className="text-warning text-sm hover:underline">
                        Review
                      </a>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
