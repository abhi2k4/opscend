import type { Metadata } from "next";
import { ConsoleShell } from "@/components/console/shell";
import { ThemeScope } from "@/lib/theme";

export const metadata: Metadata = { title: "Console" };

export default function ConsoleLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <ThemeScope />
      <ConsoleShell>{children}</ConsoleShell>
    </>
  );
}
