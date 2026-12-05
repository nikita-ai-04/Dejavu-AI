import "./globals.css";
import { IBM_Plex_Sans, IBM_Plex_Mono } from "next/font/google";
const sans = IBM_Plex_Sans({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--sans" });
const mono = IBM_Plex_Mono({ subsets: ["latin"], weight: ["400"], variable: "--mono" });
export const metadata = { title: "DejaVu-AI", description: "Ask once. Remember intelligently." };
export default function Root({ children }: { children: React.ReactNode }) { return <html lang="en" className={`${sans.variable} ${mono.variable}`}><body>{children}</body></html>; }
