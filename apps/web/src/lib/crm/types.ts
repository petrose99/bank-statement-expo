import type { Statement } from "@shared/types";

export interface CrmPushResult {
  success: boolean;
  externalId?: string;
  error?: string;
}

export interface CrmClient {
  pushStatement(statement: Statement, conversionId: string): Promise<CrmPushResult>;
  testConnection(): Promise<boolean>;
}
