# ADR-006: Frontend Framework

**Date:** 2026-02-18  
**Status:** Accepted

---

## DECISION
Use **Next.js 14** (App Router) with **React**, **TypeScript**, and **TailwindCSS** for the business owner dashboard.

---

## CONTEXT
We need a web dashboard for business owners to:
- View call logs, messages, appointments
- Configure business profile and FAQs
- Manage phone numbers and billing
- View analytics (calls by day, intent breakdown, costs)

Requirements:
- **Fast development:** Need to ship MVP in 6 weeks
- **SEO-friendly:** Landing page must rank for "AI voice assistant Bulgaria"
- **Real-time updates:** Show incoming calls/messages live (nice-to-have for v1)
- **Mobile-friendly:** Business owners will check on phones
- **Easy deployment:** Deploy on VPS alongside backend

---

## OPTIONS

### Option 1: Next.js 14 (App Router) — **CHOSEN**
**Technology:** React framework with SSR, App Router, built-in API routes

**Pros:**
- **Server-side rendering (SSR):** Landing page has great SEO
- **File-based routing:** `app/dashboard/calls/page.tsx` → `/dashboard/calls` (intuitive)
- **API routes:** Can build REST API in same codebase (though we're using Express separately)
- **TypeScript support:** First-class, no config needed
- **Fast Refresh:** Instant feedback during development
- **Optimized builds:** Automatic code splitting, image optimization
- **Huge ecosystem:** Tons of libraries, UI components (shadcn/ui, Radix)
- **Familiar to team:** React knowledge transfers

**Cons:**
- Bigger bundle size than Svelte/Solid (but still fast)
- App Router is newer (less Stack Overflow answers than Pages Router)

**Why App Router over Pages Router:**
- Better data fetching (Server Components fetch on server, no client-side waterfalls)
- Layouts (shared sidebar/nav without re-rendering)
- Streaming (can show partial UI while data loads)

**Bundle size:** ~85KB gzipped (React + Next.js runtime)  
**Build time:** ~30s for small app  
**Learning curve:** Low (if you know React)

**Verdict:** Industry standard for React + SEO + performance.

---

### Option 2: Vite + React
**Technology:** React with Vite bundler (no framework)

**Pros:**
- **Fastest dev server:** Instant startup, hot reload
- **Smaller runtime:** Just React, no Next.js overhead
- **Full control:** No framework opinions

**Cons:**
- **No SSR:** Landing page won't rank well (bad for SEO)
- **Manual routing:** Must set up React Router
- **No API routes:** Backend must be separate (already is, so not a con)
- More boilerplate (meta tags, code splitting, image optimization all manual)

**Verdict:** Great for SPAs, but we need SEO for landing page.

---

### Option 3: SvelteKit
**Technology:** Svelte framework with SSR

**Pros:**
- **Smaller bundles:** ~30-40KB (half of Next.js)
- **Faster runtime:** No virtual DOM
- **Great DX:** Less boilerplate than React
- **SSR support:** Good for SEO

**Cons:**
- **Smaller ecosystem:** Fewer UI libraries than React
- **Learning curve:** Team would need to learn Svelte
- **Less hiring pool:** Harder to find Svelte devs later

**Verdict:** Technically better, but not worth the learning curve for MVP.

---

### Option 4: Solid.js + SolidStart
**Technology:** Solid.js framework (React-like, but faster)

**Pros:**
- **Fastest performance:** Fine-grained reactivity
- **Familiar API:** JSX like React
- **Tiny bundles:** ~20-30KB

**Cons:**
- **Very new:** SolidStart just released stable
- **Small ecosystem:** Few UI libraries
- **Risky for production:** Not as battle-tested

**Verdict:** Exciting but too new for a business-critical app.

---

### Option 5: Astro
**Technology:** Multi-framework static site builder

**Pros:**
- **Perfect for landing pages:** Near-zero JS by default
- **Fast as hell:** Ship HTML + CSS, add JS only where needed
- **Framework-agnostic:** Can mix React, Svelte, Vue

**Cons:**
- **Not for dashboards:** Interactive apps need a SPA framework
- **No real-time:** Not designed for live data updates

**Verdict:** Use for marketing site (voiceai.bg), not for dashboard.

---

### Option 6: Vue 3 + Nuxt 3
**Technology:** Vue framework with SSR

**Pros:**
- **Good DX:** Cleaner than React (less boilerplate)
- **SSR support:** Good for SEO
- **Smaller bundle:** ~50-60KB

**Cons:**
- **Learning curve:** Team would need to learn Vue
- **Smaller job market:** Harder to hire Vue devs

**Verdict:** Similar to Svelte — technically fine, but not worth switching from React.

---

## CHOSEN
**Next.js 14 (App Router) + React + TypeScript + TailwindCSS**

### Why this wins:
1. **SEO:** SSR for landing page (/), app pages (/login, /pricing)
2. **Fast development:** shadcn/ui components, TailwindCSS utilities
3. **Team familiarity:** React is widely known
4. **Ecosystem:** Huge library of components, tools, tutorials
5. **Production-ready:** Used by thousands of SaaS apps

### Tech stack:
- **Framework:** Next.js 14 (App Router)
- **Language:** TypeScript
- **Styling:** TailwindCSS + shadcn/ui (Radix primitives)
- **Forms:** React Hook Form + Zod validation
- **Data fetching:** SWR (stale-while-revalidate)
- **Auth:** NextAuth.js (JWT sessions)

---

## CONSEQUENCES

### Positive:
- Fast MVP development (shadcn/ui gives us 90% of UI components)
- Great SEO for landing pages
- Easy to hire React developers later
- Can add real-time features with WebSockets/Server-Sent Events

### Negative:
- Larger bundle size than Svelte/Solid (~85KB vs 30KB)
- App Router learning curve (but worth it for Server Components)

### Mitigation:
- Use Server Components where possible (reduce client-side JS)
- Lazy load heavy components (calendar, charts)
- Optimize images with Next.js Image component

---

## IMPLEMENTATION NOTES

### Project Setup
```bash
npx create-next-app@latest dashboard --typescript --tailwind --app
cd dashboard
npm install swr react-hook-form zod @radix-ui/react-dialog date-fns
npx shadcn-ui@latest init
```

### Directory Structure
```
dashboard/
├── src/
│   ├── app/                  # App Router pages
│   │   ├── layout.tsx        # Root layout
│   │   ├── page.tsx          # Landing page (SEO)
│   │   ├── login/
│   │   │   └── page.tsx
│   │   └── dashboard/        # Protected routes
│   │       ├── layout.tsx    # Dashboard layout (sidebar)
│   │       ├── page.tsx      # Overview
│   │       ├── calls/
│   │       ├── messages/
│   │       └── appointments/
│   │
│   ├── components/           # React components
│   │   ├── ui/               # shadcn/ui primitives
│   │   ├── CallLogTable.tsx
│   │   └── Sidebar.tsx
│   │
│   ├── lib/                  # Utilities
│   │   ├── api.ts            # Fetch wrapper for backend API
│   │   └── auth.ts
│   │
│   └── types/
│       └── api.ts            # TypeScript types for API responses
```

### Example Page (Call Log)
```tsx
// src/app/dashboard/calls/page.tsx
import useSWR from 'swr';
import { CallLogTable } from '@/components/CallLogTable';

const fetcher = (url: string) => fetch(url).then(r => r.json());

export default function CallsPage() {
  const { data, error, isLoading } = useSWR('/api/calls', fetcher);
  
  if (isLoading) return <div>Loading...</div>;
  if (error) return <div>Error loading calls</div>;
  
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Call Log</h1>
      <CallLogTable calls={data.data} />
    </div>
  );
}
```

### API Client
```typescript
// src/lib/api.ts
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3000/api';

export async function apiRequest<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers
    },
    credentials: 'include'  // Send cookies (JWT)
  });
  
  if (!res.ok) {
    throw new Error(`API error: ${res.status}`);
  }
  
  return res.json();
}
```

---

## STYLING APPROACH

### TailwindCSS + shadcn/ui
**Why Tailwind:**
- Utility-first (fast prototyping)
- No CSS files to manage
- Consistent design system

**Why shadcn/ui:**
- Pre-built accessible components (dialogs, dropdowns, tables)
- Built on Radix UI (WCAG 2.1 compliant)
- Copy-paste into codebase (no npm dependency hell)

**Example component:**
```tsx
// Button component (from shadcn/ui)
import { Button } from '@/components/ui/button';

<Button variant="outline" size="lg">
  Book Appointment
</Button>
```

---

## DEPLOYMENT

### Production Build
```bash
npm run build  # Creates .next/ directory with optimized assets
npm start      # Runs production server on port 3000
```

### Serve via Nginx (reverse proxy)
```nginx
# /etc/nginx/sites-available/voiceai
server {
  listen 80;
  server_name app.voiceai.bg;
  
  location / {
    proxy_pass http://localhost:3001;  # Next.js server
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection 'upgrade';
    proxy_set_header Host $host;
  }
}
```

### Docker (optional)
```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3001
CMD ["npm", "start"]
```

---

## PERFORMANCE OPTIMIZATION

### Built-in Next.js optimizations:
- Automatic code splitting (each route = separate bundle)
- Image optimization (WebP, lazy loading)
- Font optimization (Google Fonts served from same origin)

### Manual optimizations:
- Use Server Components where possible (no JS shipped to client)
- Lazy load heavy components:
  ```tsx
  const CalendarView = dynamic(() => import('@/components/CalendarView'), {
    loading: () => <Skeleton />,
    ssr: false  // Client-side only
  });
  ```
- Debounce search inputs (don't hit API on every keystroke)

---

## REAL-TIME FEATURES (Phase 2)

For live call/message updates:

### Option 1: Polling with SWR
```tsx
const { data } = useSWR('/api/calls', fetcher, {
  refreshInterval: 5000  // Poll every 5s
});
```

### Option 2: Server-Sent Events (better)
```tsx
useEffect(() => {
  const eventSource = new EventSource('/api/stream/calls');
  eventSource.onmessage = (event) => {
    const newCall = JSON.parse(event.data);
    mutate(calls => [...calls, newCall], false);
  };
  return () => eventSource.close();
}, []);
```

### Option 3: WebSockets (Phase 3)
Full bidirectional real-time (overkill for MVP).

---

## ALTERNATIVES IF THIS FAILS

### If Next.js proves too complex:
1. **Switch to Vite + React Router** (lose SSR, but simpler)
2. **Use Pages Router** (older but more examples)
3. **Static HTML + htmx** (radical simplicity, but less interactive)

### If performance is an issue:
- Migrate to SvelteKit (smaller bundles)
- Use Astro for landing pages, keep Next.js for dashboard

---

## REFERENCES
- Next.js 14 docs: https://nextjs.org/docs
- shadcn/ui: https://ui.shadcn.com/
- TailwindCSS: https://tailwindcss.com/
- SWR: https://swr.vercel.app/
