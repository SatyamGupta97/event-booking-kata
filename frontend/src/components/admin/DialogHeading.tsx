export function DialogHeading({ id, eyebrow, title }: { id: string; eyebrow: string; title: string }) {
  return (
    <div className="flex flex-col gap-1.5 pr-10">
      <span className="font-mono text-[11px] tracking-[0.18em] uppercase">{eyebrow}</span>
      <h2 id={id} className="font-display text-[44px] leading-[0.9] font-extrabold break-words uppercase">
        {title}
      </h2>
    </div>
  )
}
