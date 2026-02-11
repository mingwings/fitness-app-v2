import { useState, useEffect } from 'react';
import { listSessions, deleteSession } from '@/api/mindfulness';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { useToast } from '@/components/ui/toast';
import QuickLogModal from '@/components/QuickLogModal';
import { Brain } from 'lucide-react';

export default function MindfulnessPage() {
  const [sessions, setSessions] = useState(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [deleting, setDeleting] = useState(null);
  const toast = useToast();

  const load = () => listSessions({}).then(setSessions).catch(() => toast.error('Failed to load sessions'));
  useEffect(load, []);

  useEffect(() => {
    const handler = (e) => { if (!e.detail?.type || e.detail.type === 'mindfulness') load(); };
    window.addEventListener('quicklog-saved', handler);
    return () => window.removeEventListener('quicklog-saved', handler);
  }, []);

  const handleDelete = async (id) => {
    setDeleting(id);
    try {
      await deleteSession(id);
      load();
    } catch {
      toast.error('Failed to delete session');
    }
    setDeleting(null);
  };

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Mindfulness</h1>
        <Button onClick={() => setModalOpen(true)}>+ Log Session</Button>
      </div>

      {!sessions && (
        <div className="flex justify-center py-12">
          <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      )}

      {sessions && sessions.items.length === 0 && (
        <div className="flex flex-col items-center gap-3 py-16 text-muted-foreground">
          <Brain className="h-10 w-10" />
          <p className="text-sm">No sessions logged yet</p>
          <Button variant="outline" size="sm" onClick={() => setModalOpen(true)}>Log your first session</Button>
        </div>
      )}

      {sessions && sessions.items.length > 0 && (
        <div className="space-y-3">
          {sessions.items.map((s) => (
            <Card key={s.session_id}>
              <CardContent className="flex items-center justify-between p-4">
                <div>
                  <span className="font-medium">{s.mindfulness_type_name}</span>
                  <span className="ml-4 text-sm">{s.duration_minutes} min</span>
                  {s.notes && <span className="ml-4 text-sm text-muted-foreground">{s.notes}</span>}
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-sm text-muted-foreground">{s.date}</span>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleDelete(s.session_id)}
                    disabled={deleting === s.session_id}
                  >
                    {deleting === s.session_id ? 'Deleting...' : 'Delete'}
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <QuickLogModal open={modalOpen} onOpenChange={setModalOpen} initialType="mindfulness" />
    </PageWrapper>
  );
}
