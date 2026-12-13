import type { ReactNode } from 'react'

/** Ticket-shaped frame for the sign-in and register forms. */
export function AuthCard({ title, children, footer }: { title: string; children: ReactNode; footer: ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col items-center justify-center px-4 py-10">
      <p className="mb-6 font-display text-[30px] font-extrabold tracking-[0.04em] uppercase">Box Office</p>
      <section className="w-full max-w-md border-[1.5px] border-ink bg-card">
        <div className="border-b-[1.5px] border-dashed border-ink px-6 py-5">
          <h1 className="font-display text-4xl leading-none font-extrabold uppercase">{title}</h1>
        </div>
        <div className="px-6 py-6">{children}</div>
        <div className="border-t-4 border-double border-ink px-6 py-4 font-mono text-[13px]">{footer}</div>
      </section>
    </div>
  )
}
