import { useState, useEffect, useCallback } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Dumbbell, Brain, Footprints, Scale, Check, Loader2, AlertCircle } from 'lucide-react';
import { createWorkout, listExerciseTypes } from '@/api/workouts';
import { createSession, listMindfulnessTypes } from '@/api/mindfulness';
import { createSteps } from '@/api/steps';
import { createWeight } from '@/api/weight';

const ACTIVITY_TYPES = [
  { key: 'workout', label: 'Workout', icon: Dumbbell },
  { key: 'mindfulness', label: 'Mind', icon: Brain },
  { key: 'steps', label: 'Steps', icon: Footprints },
  { key: 'weight', label: 'Weight', icon: Scale },
];

const today = () => new Date().toISOString().slice(0, 10);

export default function QuickLogModal({ open, onOpenChange, initialType = null }) {
  const [activeType, setActiveType] = useState(initialType || 'workout');
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  // Shared form state
  const [date, setDate] = useState(today());
  const [notes, setNotes] = useState('');
  const [showNotes, setShowNotes] = useState(false);

  // Workout fields
  const [exerciseTypes, setExerciseTypes] = useState([]);
  const [exerciseTypeId, setExerciseTypeId] = useState('');
  const [duration, setDuration] = useState('');

  // Mindfulness fields
  const [mindfulnessTypes, setMindfulnessTypes] = useState([]);
  const [mindfulnessTypeId, setMindfulnessTypeId] = useState('');
  const [mindfulDuration, setMindfulDuration] = useState('');

  // Steps fields
  const [stepCount, setStepCount] = useState('');

  // Weight fields
  const [weightKg, setWeightKg] = useState('');

  // Load dropdown data when modal opens
  useEffect(() => {
    if (open) {
      listExerciseTypes({}).then(setExerciseTypes).catch(() => {});
      listMindfulnessTypes({}).then(setMindfulnessTypes).catch(() => {});
      // Reset state
      setSaved(false);
      setError('');
      setDate(today());
      setNotes('');
      setShowNotes(false);
      setExerciseTypeId('');
      setDuration('');
      setMindfulnessTypeId('');
      setMindfulDuration('');
      setStepCount('');
      setWeightKg('');
    }
  }, [open]);

  // Sync initialType when it changes
  useEffect(() => {
    if (initialType) setActiveType(initialType);
  }, [initialType]);

  const resetAndClose = useCallback(() => {
    setSaved(false);
    onOpenChange(false);
  }, [onOpenChange]);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    try {
      switch (activeType) {
        case 'workout':
          await createWorkout({
            exercise_type_id: Number(exerciseTypeId),
            duration_minutes: Number(duration),
            date,
            notes: notes || undefined,
          });
          break;
        case 'mindfulness':
          await createSession({
            mindfulness_type_id: Number(mindfulnessTypeId),
            duration_minutes: Number(mindfulDuration),
            date,
            notes: notes || undefined,
          });
          break;
        case 'steps':
          await createSteps({
            step_count: Number(stepCount),
            date,
            source: 'manual',
            notes: notes || null,
          });
          break;
        case 'weight':
          await createWeight({
            weight_kg: Number(weightKg),
            date,
          });
          break;
      }
      setSaved(true);
      window.dispatchEvent(new CustomEvent('quicklog-saved', { detail: { type: activeType } }));
      setTimeout(() => resetAndClose(), 800);
    } catch (err) {
      const msg = err?.response?.data?.detail || 'Failed to save. Please try again.';
      setError(msg);
    }
    setSaving(false);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[420px]">
        <DialogHeader>
          <DialogTitle>Quick Log</DialogTitle>
          <DialogDescription>Log your activity in seconds.</DialogDescription>
        </DialogHeader>

        {/* Activity Type Selector */}
        <div className="grid grid-cols-4 gap-2 mt-2">
          {ACTIVITY_TYPES.map(({ key, label, icon: Icon }) => (
            <button
              key={key}
              type="button"
              onClick={() => { setActiveType(key); setSaved(false); setError(''); }}
              className={`flex flex-col items-center gap-1.5 rounded-xl border-2 px-2 py-3 text-xs font-medium transition-all ${
                activeType === key
                  ? 'border-primary bg-primary/10 text-primary'
                  : 'border-transparent bg-secondary/50 text-muted-foreground hover:bg-secondary hover:text-foreground'
              }`}
            >
              <Icon className="h-5 w-5" />
              {label}
            </button>
          ))}
        </div>

        {/* Adaptive Form */}
        <form onSubmit={handleSave} className="mt-4 space-y-3">
          {/* ─ Workout fields ─ */}
          {activeType === 'workout' && (
            <>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Exercise Type</label>
                <select
                  value={exerciseTypeId}
                  onChange={(e) => setExerciseTypeId(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  required
                >
                  <option value="">Select type...</option>
                  {exerciseTypes.map((et) => (
                    <option key={et.exercise_type_id} value={et.exercise_type_id}>
                      {et.name} ({et.category})
                    </option>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs text-muted-foreground mb-1 block">Duration (min)</label>
                  <Input
                    type="number"
                    placeholder="30"
                    value={duration}
                    onChange={(e) => setDuration(e.target.value)}
                    required
                    min="1"
                  />
                </div>
                <div>
                  <label className="text-xs text-muted-foreground mb-1 block">Date</label>
                  <Input
                    type="date"
                    value={date}
                    onChange={(e) => setDate(e.target.value)}
                    required
                  />
                </div>
              </div>
            </>
          )}

          {/* ─ Mindfulness fields ─ */}
          {activeType === 'mindfulness' && (
            <>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Session Type</label>
                <select
                  value={mindfulnessTypeId}
                  onChange={(e) => setMindfulnessTypeId(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  required
                >
                  <option value="">Select type...</option>
                  {mindfulnessTypes.map((t) => (
                    <option key={t.mindfulness_type_id} value={t.mindfulness_type_id}>
                      {t.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs text-muted-foreground mb-1 block">Duration (min)</label>
                  <Input
                    type="number"
                    placeholder="15"
                    value={mindfulDuration}
                    onChange={(e) => setMindfulDuration(e.target.value)}
                    required
                    min="1"
                  />
                </div>
                <div>
                  <label className="text-xs text-muted-foreground mb-1 block">Date</label>
                  <Input
                    type="date"
                    value={date}
                    onChange={(e) => setDate(e.target.value)}
                    required
                  />
                </div>
              </div>
            </>
          )}

          {/* ─ Steps fields ─ */}
          {activeType === 'steps' && (
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Step Count</label>
                <Input
                  type="number"
                  placeholder="10,000"
                  value={stepCount}
                  onChange={(e) => setStepCount(e.target.value)}
                  required
                  min="1"
                />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Date</label>
                <Input
                  type="date"
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  required
                />
              </div>
            </div>
          )}

          {/* ─ Weight fields ─ */}
          {activeType === 'weight' && (
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Weight (kg)</label>
                <Input
                  type="number"
                  step="0.1"
                  placeholder="70.0"
                  value={weightKg}
                  onChange={(e) => setWeightKg(e.target.value)}
                  required
                  min="1"
                />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Date</label>
                <Input
                  type="date"
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  required
                />
              </div>
            </div>
          )}

          {/* ─ Optional notes (collapsed) ─ */}
          {activeType !== 'weight' && (
            <>
              {!showNotes ? (
                <button
                  type="button"
                  onClick={() => setShowNotes(true)}
                  className="text-xs text-muted-foreground hover:text-foreground transition-colors"
                >
                  + Add notes
                </button>
              ) : (
                <div>
                  <label className="text-xs text-muted-foreground mb-1 block">Notes</label>
                  <Input
                    placeholder="How did it go?"
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    autoFocus
                  />
                </div>
              )}
            </>
          )}

          {/* ─ Error message ─ */}
          {error && (
            <div className="flex items-center gap-2 rounded-lg border border-red-500/30 bg-red-500/5 px-3 py-2 text-sm text-red-400">
              <AlertCircle className="h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          {/* ─ Save button ─ */}
          <Button
            type="submit"
            className="w-full mt-2"
            disabled={saving || saved}
          >
            {saved ? (
              <span className="flex items-center gap-2">
                <Check className="h-4 w-4" />
                Saved
              </span>
            ) : saving ? (
              <span className="flex items-center gap-2">
                <Loader2 className="h-4 w-4 animate-spin" />
                Saving...
              </span>
            ) : (
              'Save'
            )}
          </Button>
        </form>
      </DialogContent>
    </Dialog>
  );
}
