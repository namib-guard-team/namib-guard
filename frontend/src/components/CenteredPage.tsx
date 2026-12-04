import type { ReactNode } from 'react'

// Ce cadre fournit le repère principal des pages courtes, comme l’accueil ou une erreur.
export default function CenteredPage({ children }: { children: ReactNode }) {
  return (
    <main className="grid min-h-screen place-items-center bg-anthracite px-6 font-texte text-ivoire">
      {children}
    </main>
  )
}
