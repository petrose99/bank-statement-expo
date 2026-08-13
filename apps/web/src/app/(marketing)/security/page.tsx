export default function SecurityPage() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <h1 className="text-3xl font-bold mb-4">Security</h1>
      <p className="text-muted mb-10">
        How we protect your financial data at every step.
      </p>

      <div className="space-y-8 text-foreground/80 leading-relaxed">
        <section>
          <h2 className="text-xl font-semibold mb-2">Encrypted in transit</h2>
          <p>
            All connections to Klaar use TLS 1.2+ encryption. Your bank statement never
            travels unprotected between your browser and our servers.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-2">24-hour auto-deletion</h2>
          <p>
            Uploaded PDFs and generated output files are automatically and permanently
            deleted within 24 hours. We never retain your transaction data long-term.
            Only minimal metadata (filename, bank detected, page count) is kept for your
            conversion history.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-2">No third-party data sharing</h2>
          <p>
            Your financial data is never sold, shared with, or accessible to third
            parties. Statement processing happens entirely on our own infrastructure.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-2">Minimal data storage</h2>
          <p>
            We store only what&apos;s necessary: your email, hashed password, and
            conversion metadata. Transaction content is never persisted in our database
            — it exists only in memory during processing and in temporary files until
            auto-deletion.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-2">POPIA compliant</h2>
          <p>
            Klaar is designed from the ground up for compliance with the Protection of
            Personal Information Act (POPIA). Our{" "}
            <a href="/privacy" className="text-primary underline">
              Privacy Policy
            </a>{" "}
            details your rights as a data subject, including the right to access,
            correction, and deletion of your personal information.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-2">Responsible disclosure</h2>
          <p>
            Found a security issue? Please report it to{" "}
            <a href="mailto:security@klaar.co.za" className="text-primary underline">
              security@klaar.co.za
            </a>
            . We take all reports seriously and will respond within 48 hours.
          </p>
        </section>
      </div>
    </main>
  );
}
