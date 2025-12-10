'use client';

import { ReactNode } from 'react';

export default function RootLayout({
  children,
}: {
  children: ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <title>MHPP-Upgrade | Real Estate AI Platform</title>
        <meta name="description" content="Multimodal House Price Prediction Platform" />
      </head>
      <body className="bg-slate-50">
        <div className="min-h-screen">
          {children}
        </div>
      </body>
    </html>
  );
}
