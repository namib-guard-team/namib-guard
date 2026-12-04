type PageIntroProps = {
  title: string
  description: string
}

export default function PageIntro({ title, description }: PageIntroProps) {
  return (
    <header className="max-w-2xl">
      <h1 className="font-titre text-4xl font-semibold tracking-tight text-orange-desert sm:text-6xl">
        {title}
      </h1>
      <p className="mt-4 text-lg">{description}</p>
    </header>
  )
}
