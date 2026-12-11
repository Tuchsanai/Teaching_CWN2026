import { Noto_Sans_Thai } from 'next/font/google';
import './globals.css';

const notoSansThai = Noto_Sans_Thai({
  subsets: ['thai', 'latin'],
  weight: ['300', '400', '500', '600', '700'],
  variable: '--font-noto-sans-thai',
  display: 'swap',
});

export const metadata = {
  title: 'SiteFleet — ระบบตรวจนับเครื่องจักรหนักในไซต์ก่อสร้าง',
  description: 'ตรวจนับรถขุด รถบรรทุกดิน และรถตักล้อยาง พร้อมประเมินสถานะความแออัดของไซต์งานก่อสร้าง',
};

export default function RootLayout({ children }) {
  return (
    <html lang="th" className={notoSansThai.variable}>
      <body className="min-h-screen bg-[#0d0f12] text-zinc-100 antialiased selection:bg-yellow-400 selection:text-zinc-950">
        {children}
      </body>
    </html>
  );
}
