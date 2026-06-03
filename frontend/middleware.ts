import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

const COOKIE_NAME = process.env.NEXT_PUBLIC_AUTH_COOKIE_NAME ?? 'mm_auth';

const PROTECTED_PREFIXES = [
  '/dashboard',
  '/competitors',
  '/news',
  '/sentiment',
  '/regulations',
  '/trends',
  '/risks',
  '/reports',
  '/workflows',
];

function isProtectedPath(pathname: string) {
  return PROTECTED_PREFIXES.some((p) => pathname === p || pathname.startsWith(`${p}/`));
}

export function middleware(req: NextRequest) {
  const { pathname } = req.nextUrl;

  if (pathname === '/login') return NextResponse.next();

  if (!isProtectedPath(pathname)) return NextResponse.next();

  const token = req.cookies.get(COOKIE_NAME)?.value;
  if (!token) {
    const url = req.nextUrl.clone();
    url.pathname = '/login';
    return NextResponse.redirect(url);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ['/dashboard/:path*', '/competitors/:path*', '/news/:path*', '/sentiment/:path*', '/regulations/:path*', '/trends/:path*', '/risks/:path*', '/reports/:path*', '/workflows/:path*'],
};

