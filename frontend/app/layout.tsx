import type { Metadata } from "next";
import type { ReactNode } from "react";

import "./review.css";

export const metadata: Metadata = {
  title: "Code Review",
  description: "Inspect Python source with deterministic static analysis.",
};

export default function Layout({ children }: { children: ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
