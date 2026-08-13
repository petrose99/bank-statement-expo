import Link from "next/link";
import Card from "@/components/ui/Card";
import Badge from "@/components/ui/Badge";

const plans = [
  {
    name: "Free",
    price: "R0",
    period: "/mo",
    features: ["15 pages per month", "Excel & CSV only", "All SA banks supported"],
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

export default function PricingPage() {
  return (
    <div className="min-h-screen">
      <nav className="flex items-center justify-between px-6 py-4 max-w-6xl mx-auto">
        <Link href="/" className="text-primary font-bold text-2xl">Klaar</Link>
        <div className="flex items-center gap-6">
          <Link href="/login" className="text-sm hover:text-primary transition-colors">Log in</Link>
          <Link href="/signup" className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition-colors">
            Get Started
          </Link>
        </div>
      </nav>

      <section className="px-6 py-20">
        <div className="max-w-5xl mx-auto text-center">
          <h1 className="text-4xl font-bold mb-4">Simple, transparent pricing</h1>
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
    </div>
  );
}
