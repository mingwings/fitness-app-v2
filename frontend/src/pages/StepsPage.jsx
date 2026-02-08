import { useState, useEffect } from 'react';
import { listSteps, createSteps, deleteSteps } from '@/api/steps';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Input } from '@/components/ui/input';

export default function StepsPage() {
  const [entries, setEntries] = useState({ items: [], total: 0 });
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ step_count: '', date: new Date().toISOString().slice(0, 10), notes: '' });

  const load = () => listSteps({}).then(setEntries).catch(() => {});
  useEffect(load, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    await createSteps({ step_count: Number(form.step_count), date: form.date, source: 'manual', notes: form.notes || null });
    setShowForm(false);
    setForm({ step_count: '', date: new Date().toISOString().slice(0, 10), notes: '' });
    load();
  };

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Steps</h1>
        <Button onClick={() => setShowForm(!showForm)}>{showForm ? 'Cancel' : '+ Log Steps'}</Button>
      </div>

      {showForm && (
        <Card className="mb-6">
          <CardContent className="pt-6">
            <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <Input type="number" placeholder="Step count" value={form.step_count} onChange={(e) => setForm({ ...form, step_count: e.target.value })} required min="1" />
              <Input type="date" value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} required />
              <div className="flex gap-2">
                <Input placeholder="Notes" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
                <Button type="submit">Save</Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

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
    </PageWrapper>
  );
}
