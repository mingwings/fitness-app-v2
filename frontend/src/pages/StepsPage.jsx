import { useState, useEffect } from 'react';
import { listSteps, deleteSteps } from '@/api/steps';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import QuickLogModal from '@/components/QuickLogModal';

export default function StepsPage() {
  const [entries, setEntries] = useState({ items: [], total: 0 });
  const [modalOpen, setModalOpen] = useState(false);

  const load = () => listSteps({}).then(setEntries).catch(() => {});
  useEffect(load, []);

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Steps</h1>
        <Button onClick={() => setModalOpen(true)}>+ Log Steps</Button>
      </div>

      <div className="space-y-3">
        {entries.items.map((s) => (
          <Card key={s.step_id}>
            <CardContent className="flex items-center justify-between py-4 px-6">
              <div>
                <span className="font-medium">{s.step_count.toLocaleString()} steps</span>
                <span className="ml-3 text-sm text-muted-foreground">{s.source}</span>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-sm text-muted-foreground">{s.date}</span>
                <Button variant="ghost" size="sm" onClick={() => { deleteSteps(s.step_id).then(load); }}>Delete</Button>
              </div>
            </CardContent>
          </Card>
        ))}
        {entries.items.length === 0 && <p className="text-center text-muted-foreground py-8">No steps logged yet.</p>}
      </div>

      <QuickLogModal open={modalOpen} onOpenChange={(v) => { setModalOpen(v); if (!v) load(); }} initialType="steps" />
    </PageWrapper>
  );
}
