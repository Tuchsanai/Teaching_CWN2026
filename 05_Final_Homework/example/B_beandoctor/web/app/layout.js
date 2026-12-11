import { Noto_Sans_Thai } from 'next/font/google';
import './globals.css';

const notoSansThai = Noto_Sans_Thai({
  subsets: ['thai', 'latin'],
  weight: ['300', '400', '500', '600', '700'],
  variable: '--font-noto-sans-thai',
  display: 'swap',
});

export const metadata = {
  title: 'BeanDoctor — ระบบตรวจคัดกรองโรคใบถั่ว',
  description: 'ผู้ช่วยเกษตรกรวิเคราะห์สุขภาพใบถั่วจากภาพถ่าย พร้อมคำแนะนำการดูแลแบบเข้าใจง่าย',
};

export default function RootLayout({ children }) {
  return (
    <html lang="th" className={notoSansThai.variable}>
      <body className="font-sans min-h-screen bg-cream-100 text-stone-800">
        {children}
      </body>
    </html>
  );
}
