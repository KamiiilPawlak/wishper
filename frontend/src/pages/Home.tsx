import { Button } from '@/components/ui/button'

function Home() {
  return (
    <section className="flex flex-col items-start gap-4 py-10 sm:py-16">
      <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">Twoje nagrania</h1>
      <p className="text-muted-foreground max-w-prose text-sm sm:text-base">
        Prześlij nagranie, aby otrzymać transkrypcję, streszczenie i rozdziały.
      </p>
      <Button>Dodaj nagranie</Button>
    </section>
  )
}

export default Home
