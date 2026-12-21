import { Search } from 'lucide-react'

import AudioDropzone from '@/components/AudioDropzone'
import RecordingsTable from '@/components/RecordingsTable'
import { InputGroup, InputGroupAddon, InputGroupInput } from '@/components/ui/input-group'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { useFilterStore } from '@/stores/filterStore'

function Home() {
  const searchQuery = useFilterStore((state) => state.searchQuery)
  const setSearchQuery = useFilterStore((state) => state.setSearchQuery)

  return (
    <section className="flex min-h-0 flex-1 flex-col gap-6 pt-4 pb-10 sm:pb-16">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">Twoje nagrania</h1>
        <p className="text-muted-foreground max-w-prose text-sm sm:text-base">
          Transkrypcje, streszczenia i rozdziały w kilka minut.
        </p>
      </div>

      <AudioDropzone />

      <Tabs defaultValue="all" className="min-h-0 w-full flex-1 gap-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <TabsList>
            <TabsTrigger value="all">Wszystkie</TabsTrigger>
            <TabsTrigger value="in_progress">W trakcie</TabsTrigger>
            <TabsTrigger value="done">Gotowe</TabsTrigger>
          </TabsList>

          <InputGroup className="bg-card sm:max-w-sm">
            <InputGroupAddon>
              <Search />
            </InputGroupAddon>
            <InputGroupInput
              placeholder="Szukaj…"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </InputGroup>
        </div>

        <div className="border-border bg-card min-h-0 w-full flex-1 overflow-hidden rounded-xl border">
          <TabsContent value="all" className="m-0">
            <RecordingsTable tab="all" />
          </TabsContent>
          <TabsContent value="in_progress" className="m-0">
            <RecordingsTable tab="in_progress" />
          </TabsContent>
          <TabsContent value="done" className="m-0">
            <RecordingsTable tab="done" />
          </TabsContent>
        </div>
      </Tabs>
    </section>
  )
}

export default Home
