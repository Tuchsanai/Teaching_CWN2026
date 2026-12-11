// บอกหน้าเว็บว่าเซิร์ฟเวอร์รันโหมดไหน (mock | gpu)
export const dynamic = 'force-dynamic';
export async function GET() {
  return Response.json({ mode: process.env.AI_MODE === 'gpu' ? 'gpu' : 'mock' });
}
