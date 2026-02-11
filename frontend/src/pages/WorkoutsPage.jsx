import { useState, useEffect } from 'react';
import { listWorkouts, deleteWorkout } from '@/api/workouts';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { useToast } from '@/components/ui/toast';
import QuickLogModal from '@/components/QuickLogModal';
import { Dumbbell } from 'lucide-react';

export default function WorkoutsPage() {
  const [workouts, setWorkouts] = useState(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [deleting, setDeleting] = useState(null);
  const toast = useToast();

  const load = () => listWorkouts({}).then(setWorkouts).catch(() => toast.error('Failed to load workouts'));
  useEffect(load, []);

  useEffect(() => {
    const handler = (e) => { if (!e.detail?.type || e.detail.type === 'workout') load(); };
    window.addEventListener('quicklog-saved', handler);
    return () => window.removeEventListener('quicklog-saved', handler);
  }, []);

  const handleDelete = async (id) => {
    setDeleting(id);
    try {
      await deleteWorkout(id);
      load();
    } catch {
      toast.error('Failed to delete workout');
    }
    setDeleting(null);
  };

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Workouts</h1>
        <Button onClick={() => setModalOpen(true)}>+ Log Workout</Button>
      </div>

      {/* Loading state */}
      {!workouts && (
        <div className="flex justify-center py-12">
          <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      )}

      {/* Empty state */}
      {workouts && workouts.items.length === 0 && (
        <div className="flex flex-col items-center gap-3 py-16 text-muted-foreground">
          <Dumbbell className="h-10 w-10" />
          <p className="text-sm">No workouts logged yet</p>
          <Button variant="outline" size="sm" onClick={() => setModalOpen(true)}>Log your first workout</Button>
        </div>
      )}

      {/* List */}
      {workouts && workouts.items.length > 0 && (
        <div className="space-y-3">
          {workouts.items.map((w) => (
            <Card key={w.workout_id}>
              <CardContent className="flex items-center justify-between p-4">
                <div>
                  <span className="font-medium">{w.exercise_type_name}</span>
                  <span className="ml-2 text-sm text-muted-foreground">{w.exercise_category}</span>
                  <span className="ml-4 text-sm">{w.duration_minutes} min</span>
                  {w.notes && <span className="ml-4 text-sm text-muted-foreground">{w.notes}</span>}
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-sm text-muted-foreground">{w.date}</span>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleDelete(w.workout_id)}
                    disabled={deleting === w.workout_id}
                  >
                    {deleting === w.workout_id ? 'Deleting...' : 'Delete'}
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <QuickLogModal open={modalOpen} onOpenChange={setModalOpen} initialType="workout" />
    </PageWrapper>
  );
}
