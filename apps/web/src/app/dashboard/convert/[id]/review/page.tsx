"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Badge from "@/components/ui/Badge";
import Button from "@/components/ui/Button";
import Input from "@/components/ui/Input";
import ConfidenceBadge from "@/components/ui/ConfidenceBadge";
import WarningList from "@/components/ui/WarningList";
import type { ParseResult, Statement, Transaction, FieldWarning } from "@shared/types";

interface ReviewResponse {
  id: string;
  filename: string;
  extractionMethod: string;
  confidence: number;
  reviewData: ParseResult;
}

export default function ReviewPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [data, setData] = useState<ReviewResponse | null>(null);
  const [statement, setStatement] = useState<Statement | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`/api/convert/${id}/review`)
      .then((res) => {
        if (!res.ok) throw new Error("Not found");
        return res.json();
      })
      .then((d: ReviewResponse) => {
        setData(d);
        setStatement(d.reviewData.statement);
      })
      .catch(() => setError("Review data not found."));
  }, [id]);

  const handleFieldChange = (field: keyof Statement, value: string) => {
    if (!statement) return;
    setStatement({ ...statement, [field]: value });
  };

  const handleTransactionChange = (idx: number, field: keyof Transaction, value: string) => {
    if (!statement) return;
    const txns = [...statement.transactions];
    txns[idx] = { ...txns[idx], [field]: value };
    setStatement({ ...statement, transactions: txns });
  };

  const handleSubmit = async () => {
    if (!statement) return;
    setSubmitting(true);
    try {
      const res = await fetch(`/api/convert/${id}/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ statement }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.error || "Submission failed");
      }
      router.push(`/dashboard/convert/${id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Submission failed");
    } finally {
      setSubmitting(false);
    }
  };

  if (error) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-16 text-center">
        <p className="text-error">{error}</p>
      </div>
    );
  }

  if (!data || !statement) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-16 text-center text-zinc-400">
        Loading review...
      </div>
    );
  }

  const confidence = data.reviewData.confidence;
  const warnings = data.reviewData.warnings;
  const fieldConfidences = confidence.fields;

  const getFieldConfidence = (name: string): number => {
    return fieldConfidences[name]?.confidence ?? 1;
  };

  return (
    <div className="max-w-3xl mx-auto px-6 py-10">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Review Extraction</h1>
          <p className="text-sm text-zinc-400 mt-1">{data.filename}</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge variant={data.extractionMethod === "text" ? "success" : data.extractionMethod === "ocr" ? "warning" : "neutral"}>
            {data.extractionMethod.toUpperCase()}
          </Badge>
          <ConfidenceBadge confidence={data.confidence} />
        </div>
      </div>

      {warnings.length > 0 && (
        <div className="mb-8">
          <WarningList warnings={warnings} />
        </div>
      )}

      <section className="mb-8">
        <h2 className="text-lg font-semibold mb-4">Account Details</h2>
        <div className="grid sm:grid-cols-2 gap-4">
          <div className="flex items-start gap-2">
            <div className="flex-1">
              <Input
                label="Account Holder"
                value={statement.account_holder}
                onChange={(e) => handleFieldChange("account_holder", e.target.value)}
              />
            </div>
            <div className="mt-7">
              <ConfidenceBadge confidence={getFieldConfidence("account_holder")} />
            </div>
          </div>
          <div className="flex items-start gap-2">
            <div className="flex-1">
              <Input
                label="Account Number"
                value={statement.account_number_masked}
                onChange={(e) => handleFieldChange("account_number_masked", e.target.value)}
              />
            </div>
            <div className="mt-7">
              <ConfidenceBadge confidence={getFieldConfidence("account_number")} />
            </div>
          </div>
          <Input
            label="Currency"
            value={statement.currency}
            onChange={(e) => handleFieldChange("currency", e.target.value)}
          />
          <Input
            label="Bank"
            value={statement.bank_id}
            onChange={(e) => handleFieldChange("bank_id", e.target.value)}
          />
          <div className="flex items-start gap-2">
            <div className="flex-1">
              <Input
                label="Opening Balance"
                value={statement.opening_balance ?? ""}
                onChange={(e) => handleFieldChange("opening_balance", e.target.value)}
              />
            </div>
            <div className="mt-7">
              <ConfidenceBadge confidence={getFieldConfidence("opening_balance")} />
            </div>
          </div>
          <div className="flex items-start gap-2">
            <div className="flex-1">
              <Input
                label="Closing Balance"
                value={statement.closing_balance ?? ""}
                onChange={(e) => handleFieldChange("closing_balance", e.target.value)}
              />
            </div>
            <div className="mt-7">
              <ConfidenceBadge confidence={getFieldConfidence("closing_balance")} />
            </div>
          </div>
          <div className="flex items-start gap-2">
            <div className="flex-1">
              <Input
                label="Period Start"
                type="date"
                value={statement.period_start ?? ""}
                onChange={(e) => handleFieldChange("period_start", e.target.value)}
              />
            </div>
            <div className="mt-7">
              <ConfidenceBadge confidence={getFieldConfidence("period_start")} />
            </div>
          </div>
          <div className="flex items-start gap-2">
            <div className="flex-1">
              <Input
                label="Period End"
                type="date"
                value={statement.period_end ?? ""}
                onChange={(e) => handleFieldChange("period_end", e.target.value)}
              />
            </div>
            <div className="mt-7">
              <ConfidenceBadge confidence={getFieldConfidence("period_end")} />
            </div>
          </div>
        </div>
      </section>

      <section className="mb-8">
        <h2 className="text-lg font-semibold mb-4">
          Transactions ({statement.transactions.length})
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border text-left">
                <th className="py-2 pr-3 font-medium">#</th>
                <th className="py-2 pr-3 font-medium">Date</th>
                <th className="py-2 pr-3 font-medium">Description</th>
                <th className="py-2 pr-3 font-medium text-right">Amount</th>
                <th className="py-2 pr-3 font-medium text-right">Balance</th>
                <th className="py-2 font-medium">Conf.</th>
              </tr>
            </thead>
            <tbody>
              {statement.transactions.map((txn, idx) => {
                const txnConf = fieldConfidences[`transaction_${idx}`]?.confidence ?? 0.9;
                return (
                  <tr key={idx} className="border-b border-border/50">
                    <td className="py-2 pr-3 text-zinc-400">{idx + 1}</td>
                    <td className="py-2 pr-3">
                      <input
                        type="date"
                        className="border border-border rounded px-2 py-1 text-sm w-36 bg-transparent"
                        value={txn.date}
                        onChange={(e) => handleTransactionChange(idx, "date", e.target.value)}
                      />
                    </td>
                    <td className="py-2 pr-3">
                      <input
                        className="border border-border rounded px-2 py-1 text-sm w-full bg-transparent"
                        value={txn.description}
                        onChange={(e) => handleTransactionChange(idx, "description", e.target.value)}
                      />
                    </td>
                    <td className="py-2 pr-3 text-right">
                      <input
                        className="border border-border rounded px-2 py-1 text-sm w-28 text-right bg-transparent"
                        value={txn.amount}
                        onChange={(e) => handleTransactionChange(idx, "amount", e.target.value)}
                      />
                    </td>
                    <td className="py-2 pr-3 text-right">
                      <input
                        className="border border-border rounded px-2 py-1 text-sm w-28 text-right bg-transparent"
                        value={txn.balance ?? ""}
                        onChange={(e) => handleTransactionChange(idx, "balance", e.target.value)}
                      />
                    </td>
                    <td className="py-2">
                      <ConfidenceBadge confidence={txnConf} showLabel={false} />
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      <div className="flex gap-3">
        <Button onClick={handleSubmit} loading={submitting} className="flex-1">
          Approve &amp; Export
        </Button>
        <Button
          variant="secondary"
          onClick={() => router.push("/dashboard")}
          className="flex-1"
        >
          Cancel
        </Button>
      </div>
    </div>
  );
}
