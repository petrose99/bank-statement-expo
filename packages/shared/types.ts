export interface Transaction {
  date: string;
  description: string;
  amount: string;
  debit: string | null;
  credit: string | null;
  balance: string | null;
  category: string;
}

export interface Statement {
  bank_id: string;
  account_holder: string;
  account_number_masked: string;
  currency: string;
  period_start: string | null;
  period_end: string | null;
  opening_balance: string | null;
  closing_balance: string | null;
  reconciled: boolean;
  reconciliation_warnings: string[];
  transactions: Transaction[];
}

export type ExportFormat = "xlsx" | "csv" | "sage" | "xero" | "quickbooks";

export type Plan = "free" | "starter" | "pro" | "enterprise";

export interface ConversionMeta {
  id: string;
  filename: string;
  bankDetected: string;
  pageCount: number;
  reconciled: boolean;
  warnings: string[];
  createdAt: string;
}

export interface FieldConfidence {
  field_name: string;
  value: string | null;
  confidence: number;
  source: string;
}

export interface FieldWarning {
  field: string;
  issue: string;
  severity: "error" | "warning" | "info";
  raw_value?: string | null;
}

export interface DocumentConfidence {
  overall: number;
  extraction_method: string;
  fields: Record<string, FieldConfidence>;
}

export interface ParseResult {
  statement: Statement;
  confidence: DocumentConfidence;
  warnings: FieldWarning[];
  extraction_method: "text" | "ocr" | "vision";
  needs_review: boolean;
}

export type CrmProvider = "hubspot" | "salesforce";

export interface CrmConfig {
  provider: CrmProvider;
  connected: boolean;
  instanceUrl?: string;
}
