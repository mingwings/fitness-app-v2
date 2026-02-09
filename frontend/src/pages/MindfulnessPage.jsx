import { useState, useEffect } from 'react';
import { listSessions, deleteSession } from '@/api/mindfulness';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import QuickLogModal from '@/components/QuickLogModal';

export default function MindfulnessPage() {
  const [sessions, setSessions] = useState({ items: [], total: 0 });
  const [modalOpen, setModalOpen] = useState(false);

  const load = () => listSessions({}).then(setSessions).catch(() => {});
  useEffect(load, []);

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Mindfulness</h1>
        <Button onClick={() => setModalOpen(true)}>+ Log Session</Button>
      </div>

      <div className="space-y-3">
        {sessions.items.map((s) => (
          <Card key={s.session_id}>
            <CardContent className="flex items-center justify-between py-4 px-6">
              <div>
                <span className="font-medium">{s.mindfulness_type_name}</span>
                <span className="ml-4 text-sm">{s.duration_minutes} min</span>
                {s.notes && <span className="ml-4 text-sm text-muted-foreground">{s.notes}</span>}
              </div>
              <div className="flex items-center gap-3">
                <span className="text-sm text-muted-foreground">{s.date}</span>
                <Button variant="ghost" size="sm" onClick={() => { deleteSession(s.session_id).then(load); }}>Delete</Button>
              </div>
            </CardContent>
          </Card>
        ))}
        {sessions.items.length === 0 && <p className="text-center text-muted-foreground py-8">No sessions logged yet.</p>}
      </div>

      <QuickLogModal open={modalOpen} onOpenChange={(v) => { setModalOpen(v); if (!v) load(); }} initialType="mindfulness" />
    </PageWrapper>
  );
}
