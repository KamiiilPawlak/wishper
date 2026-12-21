import { useState } from 'react'

import Header from '@/components/layout/Header'
import type { Recording } from '@/lib/api'
import Home from '@/pages/Home'
import RecordingDetail from '@/pages/RecordingDetail'

function App() {
  const [openRecordingId, setOpenRecordingId] = useState<string | null>(null)

  return (
    <div className="flex min-h-svh flex-col">
      <Header />
      <main className="bg-muted/50 flex w-full flex-1 flex-col px-4 sm:px-6 lg:px-8 xl:px-12">
        {openRecordingId ? (
          <RecordingDetail recordingId={openRecordingId} onBack={() => setOpenRecordingId(null)} />
        ) : (
          <Home onOpenRecording={(recording: Recording) => setOpenRecordingId(recording.id)} />
        )}
      </main>
    </div>
  )
}

export default App
