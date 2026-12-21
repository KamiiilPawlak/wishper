import Header from '@/components/layout/Header'
import Home from '@/pages/Home'

function App() {
  return (
    <div className="flex min-h-svh flex-col">
      <Header />
      <main className="bg-muted/50 flex w-full flex-1 flex-col px-4 sm:px-6 lg:px-8 xl:px-12">
        <Home />
      </main>
    </div>
  )
}

export default App
