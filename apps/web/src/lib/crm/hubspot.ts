import type { Statement } from "@shared/types";
import type { CrmClient, CrmPushResult } from "./types";

const HUBSPOT_API = "https://api.hubapi.com";

export class HubSpotClient implements CrmClient {
  constructor(private accessToken: string) {}

  async testConnection(): Promise<boolean> {
    const res = await fetch(`${HUBSPOT_API}/crm/v3/objects/contacts?limit=1`, {
      headers: { Authorization: `Bearer ${this.accessToken}` },
    });
    return res.ok;
  }

  async pushStatement(statement: Statement, conversionId: string): Promise<CrmPushResult> {
    try {
      const contactRes = await fetch(`${HUBSPOT_API}/crm/v3/objects/contacts`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${this.accessToken}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          properties: {
            firstname: statement.account_holder.split(" ")[0] || "",
            lastname: statement.account_holder.split(" ").slice(1).join(" ") || "",
            klaar_account_number: statement.account_number_masked,
            klaar_bank: statement.bank_id,
            klaar_conversion_id: conversionId,
          },
        }),
      });

      if (!contactRes.ok) {
        const err = await contactRes.json().catch(() => ({}));
        if (err.category === "CONFLICT") {
          return { success: true, externalId: "existing-contact" };
        }
        return { success: false, error: err.message || `HubSpot API error: ${contactRes.status}` };
      }

      const contact = await contactRes.json();

      const dealRes = await fetch(`${HUBSPOT_API}/crm/v3/objects/deals`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${this.accessToken}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          properties: {
            dealname: `Statement - ${statement.account_holder} - ${statement.period_start ?? "N/A"}`,
            pipeline: "default",
            dealstage: "closedwon",
            amount: statement.closing_balance ?? "0",
            klaar_bank: statement.bank_id,
            klaar_currency: statement.currency,
            klaar_period_start: statement.period_start,
            klaar_period_end: statement.period_end,
            klaar_transaction_count: String(statement.transactions.length),
            klaar_conversion_id: conversionId,
          },
        }),
      });

      if (!dealRes.ok) {
        const err = await dealRes.json().catch(() => ({}));
        return { success: false, error: err.message || `HubSpot deal creation failed: ${dealRes.status}` };
      }

      const deal = await dealRes.json();

      await fetch(`${HUBSPOT_API}/crm/v4/objects/deals/${deal.id}/associations/contacts/${contact.id}`, {
        method: "PUT",
        headers: {
          Authorization: `Bearer ${this.accessToken}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify([{ associationCategory: "HUBSPOT_DEFINED", associationTypeId: 3 }]),
      });

      return { success: true, externalId: deal.id };
    } catch (err) {
      return {
        success: false,
        error: err instanceof Error ? err.message : "HubSpot push failed",
      };
    }
  }
}
