import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '@/hooks/useAuth';
import { cn } from '@/lib/utils';

const navLinks = [
  { to: '/', label: 'Dashboard' },
  { to: '/strength', label: 'Strength' },
  { to: '/workouts', label: 'Workouts' },
  { to: '/mindfulness', label: 'Mindfulness' },
  { to: '/steps', label: 'Steps' },
  { to: '/leaderboards', label: 'Leaderboards' },
  { to: '/ai-coach', label: 'AI Coach' },
];

export function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();

  return (
    <nav className="sticky top-0 z-50 border-b bg-card/95 backdrop-blur supports-[backdrop-filter]:bg-card/60">
      <div className="mx-auto flex h-14 max-w-7xl items-center px-4">
        <Link to="/" className="mr-8 flex items-center gap-2 font-bold text-lg">
          <span className="text-primary">Stride</span>
        </Link>

        <div className="flex items-center gap-1">
          {navLinks.map(({ to, label }) => (
            <Link
              key={to}
              to={to}
              className={cn(
                'px-3 py-2 text-sm rounded-md transition-colors',
                location.pathname === to
                  ? 'text-primary font-medium bg-primary/10'
                  : 'text-muted-foreground hover:text-foreground'
              )}
            >
              {label}
            </Link>
          ))}
        </div>

        <div className="ml-auto flex items-center gap-4">
          {user && (
            <>
              <Link to="/settings" className="text-sm text-muted-foreground hover:text-foreground">
                Settings
              </Link>
              <span className="text-sm text-muted-foreground">{user.display_name}</span>
              <button
                onClick={logout}
                className="text-sm text-muted-foreground hover:text-foreground"
              >
                Logout
              </button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
