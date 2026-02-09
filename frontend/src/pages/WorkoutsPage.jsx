import { useState, useEffect } from 'react';
import { listWorkouts, deleteWorkout } from '@/api/workouts';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import QuickLogModal from '@/components/QuickLogModal';

export default function WorkoutsPage() {
  const [workouts, setWorkouts] = useState({ items: [], total: 0 });
  const [modalOpen, setModalOpen] = useState(false);

  const load = () => listWorkouts({}).then(setWorkouts).catch(() => {});
  useEffect(load, []);

  const handleDelete = async (id) => {
    await deleteWorkout(id);
    load();
  };

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Workouts</h1>
        <Button onClick={() => setModalOpen(true)}>+ Log Workout</Button>
      </div>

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

      <QuickLogModal open={modalOpen} onOpenChange={(v) => { setModalOpen(v); if (!v) load(); }} initialType="workout" />
    </PageWrapper>
  );
}
