import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
export const metadata: Metadata = { title: "小說解析百科 GNLEP", description: "小說閱讀、百科解析與知識圖譜平台" };
export default function RootLayout({ children }: { children: ReactNode }) {
 return <html lang="zh-Hant"><body>{children}</body></html>;
}
