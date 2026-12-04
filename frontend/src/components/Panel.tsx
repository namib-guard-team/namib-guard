import type { ReactNode } from 'react'

export default function Panel({ title, id, children }: { title: string; id: string; children: ReactNode }) {
  return <section className="cockpit-panel" id={id} aria-labelledby={id + '-titre'}>
    <h2 id={id + '-titre'}>{title}</h2>
    {children}
  </section>
}
