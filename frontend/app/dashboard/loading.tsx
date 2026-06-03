import { MetricSkeleton, ChartSkeleton, ListSkeleton } from '@/components/Skeleton';

export default function Loading() {
  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">
        <div className="glass-card p-8 h-[180px] flex flex-col justify-center gap-4 animate-pulse">
          <div className="h-2 w-32 bg-white/5 rounded" />
          <div className="h-10 w-64 bg-white/5 rounded" />
          <div className="h-4 w-full bg-white/5 rounded" />
        </div>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <MetricSkeleton />
          <MetricSkeleton />
          <MetricSkeleton />
          <MetricSkeleton />
        </div>

        <div className="grid gap-6 xl:grid-cols-[1fr_380px]">
          <div className="grid gap-6 md:grid-cols-2">
            <ChartSkeleton />
            <ChartSkeleton />
          </div>
          <div className="glass-card p-6 h-[400px]">
            <div className="h-4 w-32 bg-white/5 rounded mb-6" />
            <ListSkeleton rows={5} />
          </div>
        </div>
      </div>
    </main>
  );
}
