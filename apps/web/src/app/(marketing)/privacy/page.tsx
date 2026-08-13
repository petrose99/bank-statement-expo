import Link from "next/link";

export default function PrivacyPage() {
  return (
    <div className="min-h-screen">
      <nav className="flex items-center justify-between px-6 py-4 max-w-6xl mx-auto">
        <Link href="/" className="text-primary font-bold text-2xl">Klaar</Link>
      </nav>

      <article className="max-w-3xl mx-auto px-6 py-16 prose prose-zinc">
        <h1 className="text-3xl font-bold mb-8">Privacy Policy</h1>
        <p className="text-sm text-zinc-400 mb-10">Last updated: August 2026</p>

        <p>
          Klaar (&quot;we&quot;, &quot;us&quot;, &quot;our&quot;) is committed to protecting your personal information in
          accordance with the Protection of Personal Information Act, 2013 (POPIA) and other applicable South
          African legislation.
        </p>

        <h2 className="text-xl font-semibold mt-10 mb-4">1. What we collect</h2>
        <ul className="list-disc pl-6 space-y-2 text-sm text-zinc-600">
          <li>Account details: name, email address, hashed password.</li>
          <li>Uploaded bank statement PDFs (temporarily processed, not retained beyond 24 hours).</li>
          <li>Usage metadata: pages converted, formats requested, timestamps.</li>
          <li>Technical data: IP address, browser type, device identifiers for security purposes.</li>
        </ul>

        <h2 className="text-xl font-semibold mt-10 mb-4">2. How we use it</h2>
        <ul className="list-disc pl-6 space-y-2 text-sm text-zinc-600">
          <li>To convert your bank statements into the requested output formats.</li>
          <li>To manage your account and enforce usage limits.</li>
          <li>To communicate service updates and respond to support requests.</li>
          <li>To improve our parsing accuracy and service quality (using anonymised, aggregated data only).</li>
        </ul>

        <h2 className="text-xl font-semibold mt-10 mb-4">3. Data retention</h2>
        <p className="text-sm text-zinc-600">
          Uploaded PDF files and generated output files are automatically deleted 24 hours after processing.
          Account information is retained for the duration of your account. You may request deletion of your
          account and all associated data at any time.
        </p>

        <h2 className="text-xl font-semibold mt-10 mb-4">4. Your rights under POPIA</h2>
        <ul className="list-disc pl-6 space-y-2 text-sm text-zinc-600">
          <li>Access: request a copy of the personal information we hold about you.</li>
          <li>Correction: request correction of inaccurate personal information.</li>
          <li>Deletion: request deletion of your personal information.</li>
          <li>Objection: object to the processing of your personal information.</li>
          <li>Complaint: lodge a complaint with the Information Regulator.</li>
        </ul>

        <h2 className="text-xl font-semibold mt-10 mb-4">5. Security</h2>
        <p className="text-sm text-zinc-600">
          All data is encrypted in transit using TLS 1.3 and at rest using AES-256. Access to production
          systems is restricted and audited.
        </p>

        <h2 className="text-xl font-semibold mt-10 mb-4">6. Contact</h2>
        <p className="text-sm text-zinc-600">
          For privacy-related enquiries or to exercise your POPIA rights, contact our Information Officer at{" "}
          <a href="mailto:privacy@klaar.co.za" className="text-primary hover:underline">privacy@klaar.co.za</a>.
        </p>
      </article>
    </div>
  );
}
