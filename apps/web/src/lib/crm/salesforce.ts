import type { Statement } from "@shared/types";
import type { CrmClient, CrmPushResult } from "./types";

export class SalesforceClient implements CrmClient {
  constructor(
    private accessToken: string,
    private instanceUrl: string
  ) {}

  async testConnection(): Promise<boolean> {
    const res = await fetch(`${this.instanceUrl}/services/data/v59.0/sobjects`, {
      headers: { Authorization: `Bearer ${this.accessToken}` },
    });
    return res.ok;
  }

  async pushStatement(statement: Statement, conversionId: string): Promise<CrmPushResult> {
    try {
      const accountRes = await fetch(
        `${this.instanceUrl}/services/data/v59.0/sobjects/Account`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${this.accessToken}`,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            Name: statement.account_holder || "Unknown Account",
            AccountNumber: statement.account_number_masked,
            Description: `Bank: ${statement.bank_id}, Currency: ${statement.currency}`,
          }),
        }
      );

      let accountId: string;
      if (!accountRes.ok) {
        const err = await accountRes.json().catch(() => ({}));
        if (Array.isArray(err) && err[0]?.errorCode === "DUPLICATE_VALUE") {
          accountId = "existing";
        } else {
          return { success: false, error: err[0]?.message || `Salesforce error: ${accountRes.status}` };
        }
      } else {
        const account = await accountRes.json();
        accountId = account.id;
      }

      const oppRes = await fetch(
        `${this.instanceUrl}/services/data/v59.0/sobjects/Opportunity`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${this.accessToken}`,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            Name: `Statement - ${statement.account_holder} - ${statement.period_start ?? "N/A"}`,
            StageName: "Closed Won",
            CloseDate: statement.period_end ?? new Date().toISOString().split("T")[0],
            Amount: statement.closing_balance ? parseFloat(statement.closing_balance) : 0,
            Description: [
              `Bank: ${statement.bank_id}`,
              `Currency: ${statement.currency}`,
              `Period: ${statement.period_start ?? "?"} to ${statement.period_end ?? "?"}`,
              `Transactions: ${statement.transactions.length}`,
              `Reconciled: ${statement.reconciled}`,
              `Conversion ID: ${conversionId}`,
            ].join("\n"),
            ...(accountId !== "existing" ? { AccountId: accountId } : {}),
          }),
        }
      );

      if (!oppRes.ok) {
        const err = await oppRes.json().catch(() => ({}));
        return { success: false, error: err[0]?.message || `Salesforce opportunity creation failed` };
      }

      const opp = await oppRes.json();
      return { success: true, externalId: opp.id };
    } catch (err) {
      return {
        success: false,
        error: err instanceof Error ? err.message : "Salesforce push failed",
      };
    }
  }
}
