export default function TermsPage() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <h1 className="text-3xl font-bold mb-8">Terms of Service</h1>
      <p className="text-muted mb-6">Last updated: August 2026</p>

      <section className="space-y-6 text-foreground/80 leading-relaxed">
        <div>
          <h2 className="text-xl font-semibold mb-2">1. Acceptance of Terms</h2>
          <p>
            By accessing or using Klaar (&quot;the Service&quot;), you agree to be bound by these
            Terms of Service. If you do not agree, do not use the Service.
          </p>
        </div>

        <div>
          <h2 className="text-xl font-semibold mb-2">2. Description of Service</h2>
          <p>
            Klaar converts uploaded bank statement PDF files into structured accounting
            formats (Excel, CSV, Sage, Xero, QuickBooks). The Service processes files
            transiently and does not store transaction data beyond 24 hours.
          </p>
        </div>

        <div>
          <h2 className="text-xl font-semibold mb-2">3. User Accounts</h2>
          <p>
            You are responsible for maintaining the confidentiality of your account
            credentials. You must provide accurate information when creating an account
            and notify us immediately of any unauthorised use.
          </p>
        </div>

        <div>
          <h2 className="text-xl font-semibold mb-2">4. Acceptable Use</h2>
          <p>You agree not to:</p>
          <ul className="list-disc pl-6 mt-2 space-y-1">
            <li>Upload files you do not have the right to process</li>
            <li>Attempt to reverse-engineer or disrupt the Service</li>
            <li>Use the Service for money laundering or fraudulent purposes</li>
            <li>Exceed your plan&apos;s usage limits through automated means</li>
          </ul>
        </div>

        <div>
          <h2 className="text-xl font-semibold mb-2">5. Data Handling</h2>
          <p>
            Uploaded PDFs and generated output files are automatically deleted within 24
            hours of processing. We do not retain, sell, or share your financial data.
            See our <a href="/privacy" className="text-primary underline">Privacy Policy</a> for
            full details on data handling under POPIA.
          </p>
        </div>

        <div>
          <h2 className="text-xl font-semibold mb-2">6. Service Availability</h2>
          <p>
            We aim to provide reliable service but do not guarantee uninterrupted
            availability. We may modify, suspend, or discontinue any part of the Service
            with reasonable notice.
          </p>
        </div>

        <div>
          <h2 className="text-xl font-semibold mb-2">7. Limitation of Liability</h2>
          <p>
            Klaar is provided &quot;as is&quot;. We are not liable for any errors in parsed
            output. You are responsible for verifying the accuracy of converted data
            before use in accounting or tax submissions.
          </p>
        </div>

        <div>
          <h2 className="text-xl font-semibold mb-2">8. Governing Law</h2>
          <p>
            These terms are governed by the laws of the Republic of South Africa. Any
            disputes shall be subject to the jurisdiction of the South African courts.
          </p>
        </div>

        <div>
          <h2 className="text-xl font-semibold mb-2">9. Contact</h2>
          <p>
            Questions about these terms? Email us at{" "}
            <a href="mailto:legal@klaar.co.za" className="text-primary underline">
              legal@klaar.co.za
            </a>
          </p>
        </div>
      </section>
    </main>
  );
}
