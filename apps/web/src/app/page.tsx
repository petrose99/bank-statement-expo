import Link from "next/link";
import Card from "@/components/ui/Card";
import Badge from "@/components/ui/Badge";

const banksByCountry = [
  { country: "South Africa", banks: ["FNB", "Standard Bank", "ABSA", "Nedbank",
      "Capitec", "Investec", "Discovery Bank", "TymeBank", "African Bank"] },
  { country: "Lesotho", banks: ["Standard Lesotho Bank", "Nedbank Lesotho",
      "FNB Lesotho", "Lesotho Post Bank"] },
];

const steps = [
  { num: 1, title: "Upload your PDF statement", desc: "Drag and drop or browse for your bank statement PDF." },
  { num: 2, title: "We detect your bank & parse transactions", desc: "Our engine identifies your bank and extracts every transaction." },
  { num: 3, title: "Download in your preferred format", desc: "Get Excel, CSV, Sage, Xero or QuickBooks files instantly." },
];

const formats = [
  { name: "Excel / CSV", desc: "Universal spreadsheet format for any workflow." },
  { name: "Sage", desc: "Import-ready files for Sage Business Cloud." },
  { name: "Xero", desc: "Formatted for seamless Xero bank feed import." },
  { name: "QuickBooks", desc: "QBO/IIF files compatible with QuickBooks Online & Desktop." },
];

const plans = [
  {
    name: "Free",
    price: "R0",
    period: "/mo",
    features: ["15 pages per month", "Excel & CSV only", "All supported banks"],
    cta: "Get started",
    popular: false,
  },
  {
    name: "Starter",
    price: "R249",
    period: "/mo",
    features: ["500 pages per month", "All output formats", "Priority email support"],
    cta: "Start free trial",
    popular: true,
  },
  {
    name: "Pro",
    price: "R399",
    period: "/mo",
    features: ["2 000 pages per month", "All output formats", "Priority processing", "Bulk upload"],
    cta: "Start free trial",
    popular: false,
  },
  {
    name: "Enterprise",
    price: "Custom",
    period: "",
    features: ["Unlimited pages", "Dedicated SLA", "API access", "Custom integrations", "Account manager"],
    cta: "Contact sales",
    popular: false,
  },
];

const trustPoints = [
  "POPIA compliant — your data rights are respected",
  "Files auto-deleted after 24 hours",
  "Encrypted in transit and at rest",
  "We never store or share your financial data",
];

export default function Home() {
  return (
    <div className="flex flex-col min-h-screen">
      {/* Nav */}
      <nav className="flex items-center justify-between px-6 py-4 max-w-6xl mx-auto w-full">
        <Link href="/" className="text-primary font-bold text-2xl">Klaar</Link>
        <div className="flex items-center gap-6">
          <a href="#pricing" className="text-sm hover:text-primary transition-colors">Pricing</a>
          <Link href="/login" className="text-sm hover:text-primary transition-colors">Log in</Link>
          <Link href="/signup" className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition-colors">
            Get Started
          </Link>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative flex flex-col items-center text-center px-6 pt-20 pb-24 overflow-hidden">
        <div className="absolute inset-0 -z-10 bg-gradient-to-b from-primary/5 to-transparent" />
        <h1 className="max-w-3xl text-4xl sm:text-5xl font-bold tracking-tight leading-tight">
          Convert bank statements to Excel, Sage, Xero &amp; QuickBooks in seconds
        </h1>
        <p className="mt-6 max-w-xl text-lg text-zinc-500">
          Upload your PDF bank statement and get clean, import-ready files for your accounting software.
        </p>
        <Link
          href="/signup"
          className="mt-8 rounded-lg bg-primary px-8 py-3 text-base font-semibold text-white hover:bg-primary-dark transition-colors"
        >
          Start converting — it&apos;s free
        </Link>
      </section>

      {/* Supported Banks */}
      <section className="py-12 bg-muted/50">
        <div className="max-w-4xl mx-auto px-6">
          <p className="text-center text-sm font-medium text-zinc-400 mb-4">SUPPORTED BANKS</p>
          <div className="space-y-6">
            {banksByCountry.map((group) => (
              <div key={group.country}>
                <p className="text-center text-xs font-medium text-zinc-400 mb-2">{group.country}</p>
                <div className="flex flex-wrap justify-center gap-3">
                  {group.banks.map((bank) => (
                    <span key={bank} className="rounded-full bg-white border border-border px-4 py-1.5 text-sm font-medium text-zinc-700 shadow-sm">
                      {bank}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-20 px-6">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-3xl font-bold text-center mb-14">How it works</h2>
          <div className="grid md:grid-cols-3 gap-10">
            {steps.map((step) => (
              <div key={step.num} className="flex flex-col items-center text-center gap-4">
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary text-white text-lg font-bold">
                  {step.num}
                </div>
                <h3 className="font-semibold text-lg">{step.title}</h3>
                <p className="text-sm text-zinc-500">{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Output formats */}
      <section className="py-20 px-6 bg-muted/30">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-3xl font-bold text-center mb-14">Output formats</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {formats.map((f) => (
              <div key={f.name} className="bg-card rounded-2xl shadow-sm border border-border p-6 text-center">
                <h3 className="font-semibold mb-2">{f.name}</h3>
                <p className="text-sm text-zinc-500">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-20 px-6">
        <div className="max-w-5xl mx-auto text-center">
          <h2 className="text-3xl font-bold mb-4">Simple, transparent pricing</h2>
          <p className="text-zinc-500 mb-14 text-lg">Start free. Upgrade when you need more.</p>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6 text-left">
            {plans.map((plan) => (
              <Card
                key={plan.name}
                className={`flex flex-col ${plan.popular ? "ring-2 ring-primary relative" : ""}`}
              >
                {plan.popular && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                    <Badge variant="success">Popular</Badge>
                  </div>
                )}
                <h3 className="font-semibold text-lg">{plan.name}</h3>
                <div className="mt-4 mb-6">
                  <span className="text-3xl font-bold">{plan.price}</span>
                  <span className="text-zinc-400 text-sm">{plan.period}</span>
                </div>
                <ul className="space-y-3 mb-8 flex-1">
                  {plan.features.map((f) => (
                    <li key={f} className="flex items-start gap-2 text-sm text-zinc-600">
                      <svg className="h-4 w-4 mt-0.5 text-primary flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                      </svg>
                      {f}
                    </li>
                  ))}
                </ul>
                <Link
                  href="/signup"
                  className={`block text-center rounded-lg px-4 py-2.5 text-sm font-medium transition-colors ${
                    plan.popular
                      ? "bg-primary text-white hover:bg-primary-dark"
                      : "border border-border hover:bg-muted"
                  }`}
                >
                  {plan.cta}
                </Link>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Security / POPIA */}
      <section className="py-20 px-6">
        <div className="max-w-2xl mx-auto text-center">
          <h2 className="text-3xl font-bold mb-6">Your data is safe</h2>
          <p className="text-zinc-500 mb-10">We take data protection seriously. Klaar is designed with privacy at its core.</p>
          <ul className="space-y-4 text-left max-w-md mx-auto">
            {trustPoints.map((point) => (
              <li key={point} className="flex items-start gap-3 text-sm">
                <span className="mt-0.5 h-5 w-5 flex-shrink-0 rounded-full bg-success/10 flex items-center justify-center">
                  <svg className="h-3 w-3 text-success" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                  </svg>
                </span>
                {point}
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8 px-6 mt-auto">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-zinc-400">
          <p>&copy; {new Date().getFullYear()} Klaar. All rights reserved.</p>
          <div className="flex gap-6">
            <Link href="/privacy" className="hover:text-primary transition-colors">Privacy</Link>
            <Link href="/terms" className="hover:text-primary transition-colors">Terms</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
