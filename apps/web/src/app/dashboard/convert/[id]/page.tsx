"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Badge from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import StatusPill from "@/components/ui/StatusPill";

interface ConversionDetail {
  id: string;
  filename: string;
  bank: string | null;
  reconciled: boolean;
  warnings: string[];
  formats: string[];
  pages: number;
  createdAt: string;
}

interface CrmIntegration {
  id: string;
  provider: "hubspot" | "salesforce";
}

const formatLabels: Record<string, string> = {
  xlsx: "Excel (.xlsx)",
  csv: "CSV",
  sage: "Sage",
  xero: "Xero",
  qbo: "QuickBooks",
};

export default function ConversionResultPage() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<ConversionDetail | null>(null);
  const [error, setError] = useState("");
  const [integrations, setIntegrations] = useState<CrmIntegration[]>([]);
  const [pushing, setPushing] = useState<string | null>(null);
  const [pushResult, setPushResult] = useState<{ provider: string; success: boolean; message: string } | null>(null);

  useEffect(() => {
    fetch(`/api/convert/${id}`)
      .then((res) => {
        if (!res.ok) throw new Error("Not found");
        return res.json();
      })
      .then(setData)
      .catch(() => setError("Conversion not found."));

    fetch("/api/crm")
      .then((res) => (res.ok ? res.json() : { integrations: [] }))
      .then((d) => setIntegrations(d.integrations ?? []));
  }, [id]);

  async function handlePushToCrm(provider: string) {
    setPushing(provider);
    setPushResult(null);

    const res = await fetch(`/api/convert/${id}/push`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ provider, statement: data }),
    });

    const result = await res.json();
    setPushing(null);

    if (res.ok) {
      setPushResult({ provider, success: true, message: `Pushed to ${provider === "hubspot" ? "HubSpot" : "Salesforce"}.` });
    } else {
      setPushResult({ provider, success: false, message: result.error || "Push failed." });
    }
  }

  if (error) {
    return (
      <div className="max-w-2xl mx-auto px-6 py-16 text-center">
        <p className="text-error">{error}</p>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="max-w-2xl mx-auto px-6 py-16 text-center text-zinc-400">
        Loading...
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto px-6 py-10">
      <h1 className="text-2xl font-bold mb-2">{data.filename}</h1>

      <div className="flex flex-wrap items-center gap-3 mb-8">
        {data.bank && <Badge variant="neutral">{data.bank}</Badge>}
        <StatusPill reconciled={data.reconciled} warnings={data.warnings} />
        <span className="text-sm text-zinc-400">{data.pages} pages</span>
      </div>

      {data.warnings.length > 0 && (
        <div className="mb-8 rounded-lg border border-warning/30 bg-warning/5 p-4">
          <h3 className="text-sm font-medium text-warning mb-2">Warnings</h3>
          <ul className="list-disc pl-5 space-y-1 text-sm text-zinc-600">
            {data.warnings.map((w, i) => (
              <li key={i}>{w}</li>
            ))}
          </ul>
        </div>
      )}

      <h2 className="text-lg font-semibold mb-4">Download</h2>
      <div className="grid sm:grid-cols-2 gap-3 mb-6">
        {data.formats.map((fmt) => (
          <a key={fmt} href={`/api/convert/${id}/download?format=${fmt}`} download>
            <Button variant="secondary" className="w-full justify-center">
              {formatLabels[fmt] ?? fmt}
            </Button>
          </a>
        ))}
      </div>

      <a href={`/api/convert/${id}/download`} download>
        <Button className="w-full justify-center">Download All (ZIP)</Button>
      </a>

      {integrations.length > 0 && (
        <div className="mt-10">
          <h2 className="text-lg font-semibold mb-4">Push to CRM</h2>
          <div className="grid sm:grid-cols-2 gap-3">
            {integrations.map((integration) => (
              <Button
                key={integration.provider}
                variant="secondary"
                className="w-full justify-center"
                loading={pushing === integration.provider}
                onClick={() => handlePushToCrm(integration.provider)}
              >
                {integration.provider === "hubspot" ? "HubSpot" : "Salesforce"}
              </Button>
            ))}
          </div>
          {pushResult && (
            <p className={`mt-3 text-sm ${pushResult.success ? "text-success" : "text-error"}`}>
              {pushResult.message}
            </p>
          )}
        </div>
      )}
    </div>
  );
}
