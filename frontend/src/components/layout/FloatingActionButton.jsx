import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Dumbbell, Brain, Footprints, Weight } from 'lucide-react';

const actions = [
  { to: '/workouts?new=1', label: 'Workout', icon: Dumbbell },
  { to: '/mindfulness?new=1', label: 'Mindfulness', icon: Brain },
  { to: '/steps?new=1', label: 'Steps', icon: Footprints },
  { to: '/workouts?new=weight', label: 'Weight', icon: Weight },
];

export function FloatingActionButton() {
  const [open, setOpen] = useState(false);

  return (
    <div className="fixed bottom-6 right-6 z-50">
      {open && (
        <div className="mb-3 flex flex-col gap-2">
          {actions.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              onClick={() => setOpen(false)}
              className="flex items-center gap-2 rounded-full bg-card border px-4 py-2 text-sm shadow-lg hover:bg-secondary transition-colors"
            >
              <Icon className="h-4 w-4" />
              {label}
            </Link>
          ))}
        </div>
      )}
      <button
        onClick={() => setOpen(!open)}
        className="flex h-14 w-14 items-center justify-center rounded-full bg-primary text-primary-foreground shadow-lg hover:bg-primary/90 transition-transform hover:scale-105"
      >
        <Plus className={`h-6 w-6 transition-transform ${open ? 'rotate-45' : ''}`} />
      </button>
    </div>
  );
}
