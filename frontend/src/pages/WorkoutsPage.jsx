import { useState, useEffect } from 'react';
import { listWorkouts, createWorkout, deleteWorkout, listExerciseTypes } from '@/api/workouts';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';

export default function WorkoutsPage() {
  const [workouts, setWorkouts] = useState({ items: [], total: 0 });
  const [exerciseTypes, setExerciseTypes] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ exercise_type_id: '', duration_minutes: '', date: new Date().toISOString().slice(0, 10), notes: '' });

  const load = () => {
    listWorkouts({}).then(setWorkouts).catch(() => {});
    listExerciseTypes({}).then(setExerciseTypes).catch(() => {});
  };

  useEffect(load, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    await createWorkout({ ...form, exercise_type_id: Number(form.exercise_type_id), duration_minutes: Number(form.duration_minutes) });
    setShowForm(false);
    setForm({ exercise_type_id: '', duration_minutes: '', date: new Date().toISOString().slice(0, 10), notes: '' });
    load();
  };

  const handleDelete = async (id) => {
    await deleteWorkout(id);
    load();
  };

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Workouts</h1>
        <Button onClick={() => setShowForm(!showForm)}>{showForm ? 'Cancel' : '+ Log Workout'}</Button>
      </div>

      {showForm && (
        <Card className="mb-6">
          <CardContent className="pt-6">
            <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <select
                value={form.exercise_type_id}
                onChange={(e) => setForm({ ...form, exercise_type_id: e.target.value })}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                required
              >
                <option value="">Select exercise type</option>
                {exerciseTypes.map((et) => (
                  <option key={et.exercise_type_id} value={et.exercise_type_id}>{et.name} ({et.category})</option>
                ))}
              </select>
              <Input type="number" placeholder="Duration (min)" value={form.duration_minutes} onChange={(e) => setForm({ ...form, duration_minutes: e.target.value })} required min="1" />
              <Input type="date" value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} required />
              <div className="flex gap-2">
                <Input placeholder="Notes (optional)" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
                <Button type="submit">Save</Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      <div className="space-y-3">
        {workouts.items.map((w) => (
          <Card key={w.workout_id}>
            <CardContent className="flex items-center justify-between py-4 px-6">
              <div>
                <span className="font-medium">{w.exercise_type_name}</span>
                <span className="ml-2 text-sm text-muted-foreground">{w.exercise_category}</span>
                <span className="ml-4 text-sm">{w.duration_minutes} min</span>
                {w.notes && <span className="ml-4 text-sm text-muted-foreground">{w.notes}</span>}
              </div>
              <div className="flex items-center gap-3">
                <span className="text-sm text-muted-foreground">{w.date}</span>
                <Button variant="ghost" size="sm" onClick={() => handleDelete(w.workout_id)}>Delete</Button>
              </div>
            </CardContent>
          </Card>
        ))}
        {workouts.items.length === 0 && (
          <p className="text-center text-muted-foreground py-8">No workouts logged yet.</p>
        )}
      </div>
    </PageWrapper>
  );
}
