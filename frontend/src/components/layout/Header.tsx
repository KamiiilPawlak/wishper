import { Upload, AudioWaveform, Clapperboard, Settings, FileAudio, Menu } from 'lucide-react'

import { Button } from '@/components/ui/button'
import {
  Sheet,
  SheetClose,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from '@/components/ui/sheet'

const navLinks = [
  { href: '/nagrania', label: 'Nagrania', icon: FileAudio },
  { href: '/przetwarzanie', label: 'Przetwarzanie', icon: AudioWaveform },
  { href: '/studio', label: 'Studio', icon: Clapperboard },
  { href: '/ustawienia', label: 'Ustawienia', icon: Settings },
]

function Header() {
  return (
    <header className="border-border border-b">
      <div className="flex h-14 w-full items-center justify-between px-4 sm:px-6 lg:px-8 xl:px-12">
        <img src="/logo.svg" alt="Wishper" className="h-8 w-auto" />

        <nav className="hidden items-center gap-1 lg:flex">
          {navLinks.map(({ href, label, icon: Icon }) => (
            <Button key={href} asChild variant="ghost" size="sm" title={label}>
              <a href={href} aria-label={label}>
                <Icon />
                <span>{label}</span>
              </a>
            </Button>
          ))}
          <div className="bg-border mx-1 h-6 w-px" aria-hidden="true" />
          <Button className="px-6" aria-label="Wgraj nagranie">
            <Upload />
            <span>Wgraj</span>
          </Button>
        </nav>

        <div className="flex items-center gap-2 lg:hidden">
          <Button className="px-4" aria-label="Wgraj nagranie">
            <Upload />
            Wgraj
          </Button>
          <Sheet>
            <SheetTrigger asChild>
              <Button variant="outline" size="icon" aria-label="Otwórz menu">
                <Menu />
              </Button>
            </SheetTrigger>
            <SheetContent
              side="top"
              className="flex h-screen flex-col gap-0 p-0 data-[side=top]:h-screen"
            >
              <SheetHeader
                className="border-border border-b py-3 pr-12 pl-4"
                style={{ paddingTop: 'calc(0.75rem + env(safe-area-inset-top))' }}
              >
                <SheetTitle>
                  <img src="/logo.svg" alt="Wishper" className="h-7 w-auto" />
                </SheetTitle>
              </SheetHeader>
              <nav className="flex flex-col divide-y divide-border">
                {navLinks.map(({ href, label, icon: Icon }, index) => (
                  <SheetClose key={href} asChild>
                    <a
                      href={href}
                      className="text-foreground hover:bg-muted active:bg-muted animate-in fade-in slide-in-from-top-2 flex items-center gap-4 px-5 py-4 text-base font-medium transition-colors fill-mode-both"
                      style={{ animationDelay: `${index * 40}ms` }}
                    >
                      <span className="bg-muted flex size-9 shrink-0 items-center justify-center rounded-lg">
                        <Icon className="size-5" />
                      </span>
                      {label}
                    </a>
                  </SheetClose>
                ))}
              </nav>
              <div
                className="border-border mt-auto border-t p-4"
                style={{ paddingBottom: 'calc(1rem + env(safe-area-inset-bottom))' }}
              >
                <SheetClose asChild>
                  <Button className="w-full" size="lg" aria-label="Wgraj nagranie">
                    <Upload />
                    Wgraj nagranie
                  </Button>
                </SheetClose>
              </div>
            </SheetContent>
          </Sheet>
        </div>
      </div>
    </header>
  )
}

export default Header
