import { useState, useEffect } from 'react';
import { listSessions, createSession, deleteSession } from '@/api/mindfulness';
import { listMindfulnessTypes } from '@/api/mindfulness';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Input } from '@/components/ui/input';

export default function MindfulnessPage() {
  const [sessions, setSessions] = useState({ items: [], total: 0 });
  const [types, setTypes] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ mindfulness_type_id: '', duration_minutes: '', date: new Date().toISOString().slice(0, 10), notes: '' });

  const load = () => {
    listSessions({}).then(setSessions).catch(() => {});
    listMindfulnessTypes({}).then(setTypes).catch(() => {});
  };

  useEffect(load, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    await createSession({ ...form, mindfulness_type_id: Number(form.mindfulness_type_id), duration_minutes: Number(form.duration_minutes) });
    setShowForm(false);
    setForm({ mindfulness_type_id: '', duration_minutes: '', date: new Date().toISOString().slice(0, 10), notes: '' });
    load();
  };

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Mindfulness</h1>
        <Button onClick={() => setShowForm(!showForm)}>{showForm ? 'Cancel' : '+ Log Session'}</Button>
      </div>

      {showForm && (
        <Card className="mb-6">
          <CardContent className="pt-6">
            <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <select
                value={form.mindfulness_type_id}
                onChange={(e) => setForm({ ...form, mindfulness_type_id: e.target.value })}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                required
              >
                <option value="">Select type</option>
                {types.map((t) => (
                  <option key={t.mindfulness_type_id} value={t.mindfulness_type_id}>{t.name}</option>
                ))}
              </select>
              <Input type="number" placeholder="Duration (min)" value={form.duration_minutes} onChange={(e) => setForm({ ...form, duration_minutes: e.target.value })} required min="1" />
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
    </PageWrapper>
  );
}
