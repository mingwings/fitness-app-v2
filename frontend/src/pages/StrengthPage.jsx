import { useState, useEffect, useRef, useCallback } from 'react';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from '@/components/ui/dialog';
import { useToast } from '@/components/ui/toast';
import {
  listExercises,
  listStrengthSessions,
  getStrengthSession,
  createStrengthSession,
  deleteStrengthSession,
  getPreviousExerciseData,
  createExercise,
} from '@/api/strength';
import {
  Dumbbell,
  Plus,
  Trash2,
  Search,
  X,
  Check,
  Loader2,
  ChevronDown,
  ChevronUp,
  AlertCircle,
  BarChart3,
} from 'lucide-react';

const MUSCLE_GROUPS = [
  { value: '', label: 'All' },
  { value: 'chest', label: 'Chest' },
  { value: 'back', label: 'Back' },
  { value: 'shoulders', label: 'Shoulders' },
  { value: 'arms', label: 'Arms' },
  { value: 'legs', label: 'Legs' },
  { value: 'core', label: 'Core' },
  { value: 'full_body', label: 'Full Body' },
];

const today = () => new Date().toISOString().slice(0, 10);

/* ── Exercise Picker Modal ── */
function ExercisePicker({ open, onOpenChange, onSelect }) {
  const [exercises, setExercises] = useState([]);
  const [search, setSearch] = useState('');
  const [muscleFilter, setMuscleFilter] = useState('');
  const [loading, setLoading] = useState(false);
  const searchRef = useRef(null);

  useEffect(() => {
    if (open) {
      setSearch('');
      setMuscleFilter('');
      setLoading(true);
      listExercises({}).then((data) => {
        setExercises(data.items || []);
        setLoading(false);
      }).catch(() => setLoading(false));
      setTimeout(() => searchRef.current?.focus(), 100);
    }
  }, [open]);

  const filtered = exercises.filter((ex) => {
    if (muscleFilter && ex.muscle_group !== muscleFilter) return false;
    if (search && !ex.name.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[480px] max-h-[80vh] flex flex-col">
        <DialogHeader>
          <DialogTitle>Add Exercise</DialogTitle>
          <DialogDescription>Search or browse exercises by muscle group.</DialogDescription>
        </DialogHeader>

        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            ref={searchRef}
            placeholder="Search exercises..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-10"
          />
        </div>

        <div className="flex flex-wrap gap-1.5">
          {MUSCLE_GROUPS.map((mg) => (
            <button
              key={mg.value}
              onClick={() => setMuscleFilter(mg.value)}
              className={`rounded-full px-3 py-1 text-xs font-medium transition-colors ${
                muscleFilter === mg.value
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-secondary text-muted-foreground hover:text-foreground'
              }`}
            >
              {mg.label}
            </button>
          ))}
        </div>

        <div className="flex-1 overflow-y-auto min-h-0 space-y-1 -mx-1 px-1" style={{ maxHeight: '40vh' }}>
          {loading && (
            <div className="flex justify-center py-8">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            </div>
          )}
          {!loading && filtered.length === 0 && (
            <div className="text-center py-8 text-muted-foreground text-sm">
              {search ? 'No exercises match your search' : 'No exercises found'}
            </div>
          )}
          {filtered.map((ex) => (
            <button
              key={ex.exercise_id}
              onClick={() => { onSelect(ex); onOpenChange(false); }}
              className="flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left transition-colors hover:bg-secondary/60"
            >
              <div>
                <span className="text-sm font-medium">{ex.name}</span>
                <div className="flex gap-2 mt-0.5">
                  <span className="text-xs text-muted-foreground capitalize">{ex.muscle_group.replace('_', ' ')}</span>
                  <span className="text-xs text-muted-foreground capitalize">{ex.equipment}</span>
                </div>
              </div>
              <Plus className="h-4 w-4 text-muted-foreground" />
            </button>
          ))}
        </div>
      </DialogContent>
    </Dialog>
  );
}

/* ── Set Row ── */
function SetRow({ set, index, onChange, onRemove, showRpe }) {
  return (
    <div className="grid items-center gap-2 text-sm" style={{ gridTemplateColumns: showRpe ? '2.5rem 1fr 1fr 1fr auto' : '2.5rem 1fr 1fr auto' }}>
      <span className="text-xs text-muted-foreground text-center font-medium">{index + 1}</span>
      <Input
        type="number"
        step="0.5"
        placeholder="kg"
        value={set.weight_kg ?? ''}
        onChange={(e) => onChange({ ...set, weight_kg: e.target.value === '' ? null : e.target.value })}
        className="h-9 text-center"
      />
      <Input
        type="number"
        placeholder="reps"
        value={set.reps ?? ''}
        onChange={(e) => onChange({ ...set, reps: e.target.value === '' ? null : e.target.value })}
        className="h-9 text-center"
      />
      {showRpe && (
        <Input
          type="number"
          step="0.5"
          min="6"
          max="10"
          placeholder="RPE"
          value={set.rpe ?? ''}
          onChange={(e) => onChange({ ...set, rpe: e.target.value === '' ? null : e.target.value })}
          className="h-9 text-center"
        />
      )}
      <button onClick={onRemove} className="p-1 text-muted-foreground hover:text-red-400 transition-colors">
        <X className="h-3.5 w-3.5" />
      </button>
    </div>
  );
}

/* ── Exercise Card (within session form) ── */
function ExerciseCard({ exercise, index, onUpdate, onRemove, showRpe }) {
  const [collapsed, setCollapsed] = useState(false);

  const addSet = () => {
    const lastSet = exercise.sets[exercise.sets.length - 1];
    onUpdate({
      ...exercise,
      sets: [
        ...exercise.sets,
        {
          set_number: exercise.sets.length + 1,
          set_type: 'working',
          weight_kg: lastSet?.weight_kg ?? null,
          reps: lastSet?.reps ?? null,
          rpe: null,
        },
      ],
    });
  };

  const updateSet = (setIndex, newSet) => {
    const sets = [...exercise.sets];
    sets[setIndex] = newSet;
    onUpdate({ ...exercise, sets });
  };

  const removeSet = (setIndex) => {
    const sets = exercise.sets.filter((_, i) => i !== setIndex);
    onUpdate({ ...exercise, sets });
  };

  const totalVolume = exercise.sets.reduce((acc, s) => {
    const w = parseFloat(s.weight_kg) || 0;
    const r = parseInt(s.reps) || 0;
    return acc + w * r;
  }, 0);

  return (
    <Card className="border-border/50">
      <div className="flex items-center justify-between px-4 py-3">
        <button onClick={() => setCollapsed(!collapsed)} className="flex items-center gap-2 text-left flex-1 min-w-0">
          {collapsed ? <ChevronDown className="h-4 w-4 text-muted-foreground shrink-0" /> : <ChevronUp className="h-4 w-4 text-muted-foreground shrink-0" />}
          <div className="min-w-0">
            <span className="text-sm font-medium truncate block">{exercise.exercise_name}</span>
            <span className="text-xs text-muted-foreground">
              {exercise.sets.length} sets{totalVolume > 0 ? ` · ${totalVolume.toLocaleString()} kg vol` : ''}
            </span>
          </div>
        </button>
        <button onClick={onRemove} className="p-1.5 text-muted-foreground hover:text-red-400 transition-colors">
          <Trash2 className="h-4 w-4" />
        </button>
      </div>

      {!collapsed && (
        <CardContent className="pt-0 pb-3 space-y-2">
          {/* Header row */}
          <div className="grid items-center gap-2 text-xs text-muted-foreground font-medium" style={{ gridTemplateColumns: showRpe ? '2.5rem 1fr 1fr 1fr auto' : '2.5rem 1fr 1fr auto' }}>
            <span className="text-center">SET</span>
            <span className="text-center">KG</span>
            <span className="text-center">REPS</span>
            {showRpe && <span className="text-center">RPE</span>}
            <span className="w-[26px]" />
          </div>

          {exercise.sets.map((set, i) => (
            <SetRow
              key={i}
              set={set}
              index={i}
              onChange={(s) => updateSet(i, s)}
              onRemove={() => removeSet(i)}
              showRpe={showRpe}
            />
          ))}

          <button
            onClick={addSet}
            className="flex items-center gap-1.5 text-xs text-primary hover:text-primary/80 transition-colors pt-1"
          >
            <Plus className="h-3.5 w-3.5" />
            Add Set
          </button>
        </CardContent>
      )}
    </Card>
  );
}

/* ── Session Detail View ── */
function SessionDetail({ session, onClose }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getStrengthSession(session.session_id)
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [session.session_id]);

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
      </div>
    );
  }

  if (!data) return null;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold">{data.title || data.date}</h2>
          <p className="text-sm text-muted-foreground">
            {data.date}
            {data.duration_minutes ? ` · ${data.duration_minutes} min` : ''}
            {' · '}{data.total_sets} sets · {data.total_reps} reps · {data.total_volume.toLocaleString()} kg volume
          </p>
        </div>
        <Button variant="outline" size="sm" onClick={onClose}>Back</Button>
      </div>

      {data.exercises.map((ex) => (
        <Card key={ex.strength_exercise_id}>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm flex items-center gap-2">
              {ex.exercise_name}
              <span className="text-xs text-muted-foreground font-normal capitalize">
                {ex.muscle_group.replace('_', ' ')} · {ex.equipment}
              </span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-1">
              {ex.sets.map((s) => (
                <div key={s.set_id} className="flex items-center gap-4 text-sm">
                  <span className="text-xs text-muted-foreground w-8">#{s.set_number}</span>
                  <span>{s.weight_kg != null ? `${s.weight_kg} kg` : '—'}</span>
                  <span>{s.reps != null ? `${s.reps} reps` : '—'}</span>
                  {s.rpe != null && <span className="text-xs text-muted-foreground">RPE {s.rpe}</span>}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}

/* ── New Session Form ── */
function NewSessionForm({ onSaved, onCancel }) {
  const [title, setTitle] = useState('');
  const [date, setDate] = useState(today());
  const [duration, setDuration] = useState('');
  const [notes, setNotes] = useState('');
  const [showRpe, setShowRpe] = useState(false);
  const [exercises, setExercises] = useState([]);
  const [pickerOpen, setPickerOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const toast = useToast();

  const handleAddExercise = useCallback(async (ex) => {
    // Pre-fill from previous data
    let prefillSets = [
      { set_number: 1, set_type: 'working', weight_kg: null, reps: null, rpe: null },
      { set_number: 2, set_type: 'working', weight_kg: null, reps: null, rpe: null },
      { set_number: 3, set_type: 'working', weight_kg: null, reps: null, rpe: null },
    ];

    try {
      const prev = await getPreviousExerciseData(ex.exercise_id);
      if (prev.sets && prev.sets.length > 0) {
        prefillSets = prev.sets.map((s) => ({
          set_number: s.set_number,
          set_type: 'working',
          weight_kg: s.weight_kg,
          reps: s.reps,
          rpe: null,
        }));
      }
    } catch {
      // No previous data — use empty sets
    }

    setExercises((prev) => [
      ...prev,
      {
        exercise_id: ex.exercise_id,
        exercise_name: ex.name,
        muscle_group: ex.muscle_group,
        equipment: ex.equipment,
        order_index: prev.length,
        notes: null,
        sets: prefillSets,
      },
    ]);
  }, []);

  const updateExercise = (index, updated) => {
    const list = [...exercises];
    list[index] = updated;
    setExercises(list);
  };

  const removeExercise = (index) => {
    setExercises(exercises.filter((_, i) => i !== index));
  };

  const handleSave = async () => {
    if (exercises.length === 0) {
      setError('Add at least one exercise');
      return;
    }

    setSaving(true);
    setError('');

    try {
      await createStrengthSession({
        title: title || null,
        date,
        duration_minutes: duration ? Number(duration) : null,
        notes: notes || null,
        exercises: exercises.map((ex, i) => ({
          exercise_id: ex.exercise_id,
          order_index: i,
          notes: ex.notes || null,
          sets: ex.sets.map((s, si) => ({
            set_number: si + 1,
            set_type: s.set_type || 'working',
            weight_kg: s.weight_kg != null && s.weight_kg !== '' ? Number(s.weight_kg) : null,
            reps: s.reps != null && s.reps !== '' ? Number(s.reps) : null,
            rpe: s.rpe != null && s.rpe !== '' ? Number(s.rpe) : null,
          })),
        })),
      });
      toast.success('Session saved!');
      onSaved();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to save session');
    }
    setSaving(false);
  };

  // Volume summary
  const totalSets = exercises.reduce((acc, ex) => acc + ex.sets.length, 0);
  const totalReps = exercises.reduce((acc, ex) => acc + ex.sets.reduce((a, s) => a + (parseInt(s.reps) || 0), 0), 0);
  const totalVolume = exercises.reduce((acc, ex) => acc + ex.sets.reduce((a, s) => a + (parseFloat(s.weight_kg) || 0) * (parseInt(s.reps) || 0), 0), 0);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold">New Strength Session</h2>
        <Button variant="outline" size="sm" onClick={onCancel}>Cancel</Button>
      </div>

      {/* Session metadata */}
      <Card>
        <CardContent className="pt-4 space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs text-muted-foreground mb-1 block">Session Name (optional)</label>
              <Input placeholder="e.g. Push Day" value={title} onChange={(e) => setTitle(e.target.value)} />
            </div>
            <div>
              <label className="text-xs text-muted-foreground mb-1 block">Date</label>
              <Input type="date" value={date} onChange={(e) => setDate(e.target.value)} required />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs text-muted-foreground mb-1 block">Duration (min, optional)</label>
              <Input type="number" placeholder="45" value={duration} onChange={(e) => setDuration(e.target.value)} min="1" />
            </div>
            <div className="flex items-end pb-0.5">
              <label className="flex items-center gap-2 text-sm cursor-pointer">
                <input
                  type="checkbox"
                  checked={showRpe}
                  onChange={(e) => setShowRpe(e.target.checked)}
                  className="rounded border-input"
                />
                <span className="text-xs text-muted-foreground">Show RPE column</span>
              </label>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Exercise list */}
      {exercises.map((ex, i) => (
        <ExerciseCard
          key={`${ex.exercise_id}-${i}`}
          exercise={ex}
          index={i}
          onUpdate={(updated) => updateExercise(i, updated)}
          onRemove={() => removeExercise(i)}
          showRpe={showRpe}
        />
      ))}

      {/* Add exercise button */}
      <button
        onClick={() => setPickerOpen(true)}
        className="flex w-full items-center justify-center gap-2 rounded-lg border-2 border-dashed border-muted-foreground/30 py-4 text-sm text-muted-foreground transition-colors hover:border-primary/50 hover:text-primary"
      >
        <Plus className="h-4 w-4" />
        Add Exercise
      </button>

      {/* Volume summary */}
      {exercises.length > 0 && (
        <Card className="bg-secondary/30">
          <CardContent className="py-3">
            <div className="flex items-center justify-around text-center">
              <div>
                <div className="text-lg font-bold">{exercises.length}</div>
                <div className="text-xs text-muted-foreground">Exercises</div>
              </div>
              <div>
                <div className="text-lg font-bold">{totalSets}</div>
                <div className="text-xs text-muted-foreground">Sets</div>
              </div>
              <div>
                <div className="text-lg font-bold">{totalReps}</div>
                <div className="text-xs text-muted-foreground">Reps</div>
              </div>
              <div>
                <div className="text-lg font-bold">{totalVolume > 0 ? totalVolume.toLocaleString() : '—'}</div>
                <div className="text-xs text-muted-foreground">Volume (kg)</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-red-500/30 bg-red-500/5 px-3 py-2 text-sm text-red-400">
          <AlertCircle className="h-4 w-4 shrink-0" />
          {error}
        </div>
      )}

      {/* Save */}
      <Button className="w-full" onClick={handleSave} disabled={saving}>
        {saving ? (
          <span className="flex items-center gap-2"><Loader2 className="h-4 w-4 animate-spin" /> Saving...</span>
        ) : (
          <span className="flex items-center gap-2"><Check className="h-4 w-4" /> Save Session</span>
        )}
      </Button>

      <ExercisePicker open={pickerOpen} onOpenChange={setPickerOpen} onSelect={handleAddExercise} />
    </div>
  );
}

/* ── Main Strength Page ── */
export default function StrengthPage() {
  const [sessions, setSessions] = useState(null);
  const [view, setView] = useState('list'); // 'list' | 'new' | 'detail'
  const [selectedSession, setSelectedSession] = useState(null);
  const [deleting, setDeleting] = useState(null);
  const toast = useToast();

  const load = () => {
    listStrengthSessions({})
      .then(setSessions)
      .catch(() => toast.error('Failed to load sessions'));
  };

  useEffect(load, []);

  const handleDelete = async (id) => {
    setDeleting(id);
    try {
      await deleteStrengthSession(id);
      load();
    } catch {
      toast.error('Failed to delete session');
    }
    setDeleting(null);
  };

  if (view === 'new') {
    return (
      <PageWrapper>
        <NewSessionForm
          onSaved={() => { setView('list'); load(); }}
          onCancel={() => setView('list')}
        />
      </PageWrapper>
    );
  }

  if (view === 'detail' && selectedSession) {
    return (
      <PageWrapper>
        <SessionDetail
          session={selectedSession}
          onClose={() => { setView('list'); setSelectedSession(null); }}
        />
      </PageWrapper>
    );
  }

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Strength Training</h1>
        <Button onClick={() => setView('new')}>+ Log Session</Button>
      </div>

      {/* Loading */}
      {!sessions && (
        <div className="flex justify-center py-12">
          <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      )}

      {/* Empty */}
      {sessions && sessions.items.length === 0 && (
        <div className="flex flex-col items-center gap-3 py-16 text-muted-foreground">
          <Dumbbell className="h-10 w-10" />
          <p className="text-sm">No strength sessions logged yet</p>
          <Button variant="outline" size="sm" onClick={() => setView('new')}>Log your first session</Button>
        </div>
      )}

      {/* Session list */}
      {sessions && sessions.items.length > 0 && (
        <div className="space-y-3">
          {sessions.items.map((s) => (
            <Card key={s.session_id} className="transition-colors hover:bg-secondary/20">
              <CardContent className="flex items-center justify-between p-4">
                <button
                  className="text-left flex-1 min-w-0"
                  onClick={() => { setSelectedSession(s); setView('detail'); }}
                >
                  <div className="font-medium truncate">{s.title || 'Strength Session'}</div>
                  <div className="text-sm text-muted-foreground mt-0.5">
                    {s.date}
                    {s.duration_minutes ? ` · ${s.duration_minutes} min` : ''}
                    {' · '}{s.total_sets} sets · {s.total_volume > 0 ? `${s.total_volume.toLocaleString()} kg` : `${s.total_reps} reps`}
                  </div>
                </button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => handleDelete(s.session_id)}
                  disabled={deleting === s.session_id}
                >
                  {deleting === s.session_id ? 'Deleting...' : 'Delete'}
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </PageWrapper>
  );
}
