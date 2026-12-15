import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: '小說解析百科 GNLEP',
  description: '小說閱讀、百科知識與原文證據整合平台',
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="zh-Hant"><body>{children}</body></html>;
}
