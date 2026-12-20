import AudioDropzone from '@/components/upload/AudioDropzone'
import Header from '@/components/layout/Header'
import Home from '@/pages/Home'

function App() {
  return (
    <div className="flex min-h-svh flex-col">
      <Header />
      <main className="w-full flex-1 px-4 sm:px-6 lg:px-8 xl:px-12">
        <AudioDropzone className="mt-6" />
        <Home />
      </main>
    </div>
  )
}

export default App
