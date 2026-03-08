import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "./providers";
import { Toaster } from "react-hot-toast";

export const metadata: Metadata = {
  title: "DocuFlow — Document Processing Platform",
  description: "Internal document processing, approval, and tracking platform",
  icons: { icon: "/favicon.svg" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="h-full bg-gray-50">
      <body className="h-full antialiased">
        <Providers>
          {children}
          <Toaster
            position="top-right"
            toastOptions={{
              duration: 4000,
              style: { fontSize: "14px" },
              success: { iconTheme: { primary: "#2563eb", secondary: "#fff" } },
            }}
          />
        </Providers>
      </body>
    </html>
  );
}
