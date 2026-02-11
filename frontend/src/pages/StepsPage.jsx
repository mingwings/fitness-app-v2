import { useState, useEffect } from 'react';
import { listSteps, deleteSteps } from '@/api/steps';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { useToast } from '@/components/ui/toast';
import QuickLogModal from '@/components/QuickLogModal';
import { Footprints } from 'lucide-react';

export default function StepsPage() {
  const [entries, setEntries] = useState(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [deleting, setDeleting] = useState(null);
  const toast = useToast();

  const load = () => listSteps({}).then(setEntries).catch(() => toast.error('Failed to load steps'));
  useEffect(load, []);

  useEffect(() => {
    const handler = (e) => { if (!e.detail?.type || e.detail.type === 'steps') load(); };
    window.addEventListener('quicklog-saved', handler);
    return () => window.removeEventListener('quicklog-saved', handler);
  }, []);

  const handleDelete = async (id) => {
    setDeleting(id);
    try {
      await deleteSteps(id);
      load();
    } catch {
      toast.error('Failed to delete entry');
    }
    setDeleting(null);
  };

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Steps</h1>
        <Button onClick={() => setModalOpen(true)}>+ Log Steps</Button>
      </div>

      {!entries && (
        <div className="flex justify-center py-12">
          <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      )}

      {entries && entries.items.length === 0 && (
        <div className="flex flex-col items-center gap-3 py-16 text-muted-foreground">
          <Footprints className="h-10 w-10" />
          <p className="text-sm">No steps logged yet</p>
          <Button variant="outline" size="sm" onClick={() => setModalOpen(true)}>Log your first steps</Button>
        </div>
      )}

      {entries && entries.items.length > 0 && (
        <div className="space-y-3">
          {entries.items.map((s) => (
            <Card key={s.step_id}>
              <CardContent className="flex items-center justify-between p-4">
                <div>
                  <span className="font-medium">{s.step_count.toLocaleString()} steps</span>
                  <span className="ml-3 text-sm text-muted-foreground">{s.source}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-sm text-muted-foreground">{s.date}</span>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleDelete(s.step_id)}
                    disabled={deleting === s.step_id}
                  >
                    {deleting === s.step_id ? 'Deleting...' : 'Delete'}
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <QuickLogModal open={modalOpen} onOpenChange={setModalOpen} initialType="steps" />
    </PageWrapper>
  );
}
