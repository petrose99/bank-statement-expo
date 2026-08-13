"use client";

import { useState, useEffect, type FormEvent } from "react";
import Button from "@/components/ui/Button";
import Input from "@/components/ui/Input";
import Badge from "@/components/ui/Badge";
import Card from "@/components/ui/Card";

interface UserProfile {
  name: string;
  email: string;
  plan: string;
}

interface CrmIntegration {
  id: string;
  provider: "hubspot" | "salesforce";
  instanceUrl?: string;
  createdAt: string;
}

interface UsageInfo {
  used: number;
  limit: number;
}

const planLabels: Record<string, string> = {
  free: "Free",
  starter: "Starter",
  pro: "Pro",
  enterprise: "Enterprise",
};

const planBadgeVariant: Record<string, "neutral" | "success" | "warning"> = {
  free: "neutral",
  starter: "success",
  pro: "success",
  enterprise: "warning",
};

export default function SettingsPage() {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [usage, setUsage] = useState<UsageInfo | null>(null);
  const [integrations, setIntegrations] = useState<CrmIntegration[]>([]);
  const [loading, setLoading] = useState(true);

  const [nameInput, setNameInput] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState("");

  const [crmProvider, setCrmProvider] = useState<"hubspot" | "salesforce">("hubspot");
  const [crmToken, setCrmToken] = useState("");
  const [crmInstanceUrl, setCrmInstanceUrl] = useState("");
  const [crmConnecting, setCrmConnecting] = useState(false);
  const [crmError, setCrmError] = useState("");
  const [crmSuccess, setCrmSuccess] = useState("");

  useEffect(() => {
    async function load() {
      const [profileRes, crmRes] = await Promise.all([
        fetch("/api/settings"),
        fetch("/api/crm"),
      ]);

      if (profileRes.ok) {
        const data = await profileRes.json();
        setProfile(data.profile);
        setUsage(data.usage);
        setNameInput(data.profile.name || "");
      }

      if (crmRes.ok) {
        const data = await crmRes.json();
        setIntegrations(data.integrations ?? []);
      }

      setLoading(false);
    }
    load();
  }, []);

  async function handleSaveProfile(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    setSaveMsg("");

    const res = await fetch("/api/settings", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: nameInput }),
    });

    setSaving(false);

    if (res.ok) {
      const data = await res.json();
      setProfile(data.profile);
      setSaveMsg("Profile updated.");
    } else {
      setSaveMsg("Failed to update profile.");
    }
  }

  async function handleConnectCrm(e: FormEvent) {
    e.preventDefault();
    setCrmConnecting(true);
    setCrmError("");
    setCrmSuccess("");

    const res = await fetch("/api/crm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        provider: crmProvider,
        accessToken: crmToken,
        instanceUrl: crmProvider === "salesforce" ? crmInstanceUrl : undefined,
      }),
    });

    const data = await res.json();
    setCrmConnecting(false);

    if (!res.ok) {
      setCrmError(data.error || "Connection failed.");
      return;
    }

    setCrmSuccess(`${crmProvider === "hubspot" ? "HubSpot" : "Salesforce"} connected.`);
    setCrmToken("");
    setCrmInstanceUrl("");

    const crmRes = await fetch("/api/crm");
    if (crmRes.ok) {
      const d = await crmRes.json();
      setIntegrations(d.integrations ?? []);
    }
  }

  async function handleDisconnect(provider: string) {
    const res = await fetch(`/api/crm?provider=${provider}`, { method: "DELETE" });
    if (res.ok) {
      setIntegrations((prev) => prev.filter((i) => i.provider !== provider));
    }
  }

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-16 text-center text-zinc-400">
        Loading settings...
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-6 py-10 space-y-10">
      <h1 className="text-2xl font-bold">Settings</h1>

      {/* Profile */}
      <Card>
        <h2 className="text-lg font-semibold mb-4">Profile</h2>
        <form onSubmit={handleSaveProfile} className="space-y-4">
          <Input
            label="Name"
            value={nameInput}
            onChange={(e) => setNameInput(e.target.value)}
          />
          <Input label="Email" value={profile?.email ?? ""} disabled />
          {saveMsg && (
            <p className={`text-sm ${saveMsg.includes("Failed") ? "text-error" : "text-success"}`}>
              {saveMsg}
            </p>
          )}
          <Button type="submit" loading={saving} size="sm">
            Save
          </Button>
        </form>
      </Card>

      {/* Plan & Usage */}
      <Card>
        <h2 className="text-lg font-semibold mb-4">Plan & Usage</h2>
        <div className="flex items-center gap-3 mb-4">
          <span className="text-sm text-zinc-500">Current plan:</span>
          <Badge variant={planBadgeVariant[profile?.plan ?? "free"] ?? "neutral"}>
            {planLabels[profile?.plan ?? "free"] ?? profile?.plan}
          </Badge>
        </div>
        {usage && (
          <div className="space-y-2">
            <div className="text-sm text-zinc-500">
              <span className="font-medium text-zinc-800">{usage.used}</span> of{" "}
              <span className="font-medium text-zinc-800">
                {usage.limit === Infinity || usage.limit > 100_000 ? "Unlimited" : usage.limit}
              </span>{" "}
              pages used this month
            </div>
            <div className="h-2 w-full max-w-xs rounded-full bg-muted overflow-hidden">
              <div
                className="h-full rounded-full bg-primary transition-all"
                style={{
                  width: `${Math.min((usage.used / (usage.limit || 1)) * 100, 100)}%`,
                }}
              />
            </div>
          </div>
        )}
        {profile?.plan === "free" && (
          <p className="mt-4 text-sm text-zinc-500">
            Need more pages?{" "}
            <a href="/pricing" className="text-primary font-medium hover:underline">
              Upgrade your plan
            </a>
          </p>
        )}
      </Card>

      {/* CRM Integrations */}
      <Card>
        <h2 className="text-lg font-semibold mb-4">CRM Integrations</h2>
        <p className="text-sm text-zinc-500 mb-6">
          Connect HubSpot or Salesforce to push conversion data directly to your CRM.
        </p>

        {integrations.length > 0 && (
          <div className="space-y-3 mb-6">
            {integrations.map((integration) => (
              <div
                key={integration.id}
                className="flex items-center justify-between rounded-lg border border-border p-4"
              >
                <div>
                  <span className="font-medium text-sm">
                    {integration.provider === "hubspot" ? "HubSpot" : "Salesforce"}
                  </span>
                  {integration.instanceUrl && (
                    <span className="text-xs text-zinc-400 ml-2">{integration.instanceUrl}</span>
                  )}
                  <p className="text-xs text-zinc-400 mt-0.5">
                    Connected {new Date(integration.createdAt).toLocaleDateString()}
                  </p>
                </div>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => handleDisconnect(integration.provider)}
                >
                  Disconnect
                </Button>
              </div>
            ))}
          </div>
        )}

        <form onSubmit={handleConnectCrm} className="space-y-4">
          <div className="flex flex-col gap-1.5">
            <label className="text-sm font-medium">Provider</label>
            <select
              value={crmProvider}
              onChange={(e) => setCrmProvider(e.target.value as "hubspot" | "salesforce")}
              className="rounded-lg border border-border px-3 py-2 text-sm outline-none focus:border-primary focus:ring-1 focus:ring-primary bg-transparent"
            >
              <option value="hubspot">HubSpot</option>
              <option value="salesforce">Salesforce</option>
            </select>
          </div>
          <Input
            label="Access Token"
            type="password"
            required
            value={crmToken}
            onChange={(e) => setCrmToken(e.target.value)}
            placeholder="Paste your API access token"
          />
          {crmProvider === "salesforce" && (
            <Input
              label="Instance URL"
              required
              value={crmInstanceUrl}
              onChange={(e) => setCrmInstanceUrl(e.target.value)}
              placeholder="https://yourorg.salesforce.com"
            />
          )}
          {crmError && <p className="text-sm text-error">{crmError}</p>}
          {crmSuccess && <p className="text-sm text-success">{crmSuccess}</p>}
          <Button type="submit" loading={crmConnecting} size="sm">
            Connect
          </Button>
        </form>
      </Card>
    </div>
  );
}
