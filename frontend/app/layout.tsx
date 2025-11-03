import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Otosaha Agent - AI-Powered Search',
  description: 'Intelligent search combining internal knowledge base and web search',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  )
}

