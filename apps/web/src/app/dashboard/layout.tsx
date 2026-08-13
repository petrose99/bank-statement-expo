import Link from "next/link";
import { auth } from "@/lib/auth";
import { redirect } from "next/navigation";

export default async function DashboardLayout({ children }: { children: React.ReactNode }) {
  const session = await auth();
  if (!session?.user) redirect("/login");

  return (
    <div className="min-h-screen flex flex-col">
      <nav className="flex items-center justify-between px-6 py-4 border-b border-border">
        <Link href="/dashboard" className="text-primary font-bold text-2xl">Klaar</Link>
        <div className="flex items-center gap-4">
          <Link href="/dashboard/settings" className="text-sm text-zinc-500 hover:text-primary transition-colors">
            Settings
          </Link>
          <span className="text-sm text-zinc-500">{session.user.email}</span>
          <form action="/api/auth/signout" method="POST">
            <button type="submit" className="text-sm text-zinc-500 hover:text-primary transition-colors">
              Sign out
            </button>
          </form>
        </div>
      </nav>
      <main className="flex-1">{children}</main>
    </div>
  );
}
