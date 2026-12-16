import type { Metadata } from 'next';
import { Workspace } from '@/components/workspace';
import './globals.css';
export const metadata: Metadata = { title: 'Second Brain · TechNova', description: 'Company knowledge. Clear answers. Expertise that compounds.' };
export default function RootLayout({children}: {children: React.ReactNode}) {
  return <html lang="en"><body><Workspace>{children}</Workspace></body></html>;
}
