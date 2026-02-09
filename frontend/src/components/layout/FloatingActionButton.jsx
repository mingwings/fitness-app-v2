import { useState } from 'react';
import { Plus } from 'lucide-react';
import QuickLogModal from '@/components/QuickLogModal';

export function FloatingActionButton() {
  const [open, setOpen] = useState(false);

  return (
    <>
      <button
        onClick={() => setOpen(true)}
        className="fixed bottom-6 right-6 z-50 flex h-14 w-14 items-center justify-center rounded-full bg-primary text-primary-foreground shadow-lg hover:bg-primary/90 transition-transform hover:scale-105 active:scale-95"
        aria-label="Quick Log"
      >
        <Plus className={`h-6 w-6 transition-transform ${open ? 'rotate-45' : ''}`} />
      </button>
      <QuickLogModal open={open} onOpenChange={setOpen} />
    </>
  );
}
