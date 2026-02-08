import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getDashboard } from '@/api/dashboard';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dumbbell, Brain, Footprints, Weight } from 'lucide-react';

const quickActions = [
  { to: '/workouts', label: 'Log Workout', icon: Dumbbell },
  { to: '/mindfulness', label: 'Log Mindfulness', icon: Brain },
  { to: '/steps', label: 'Log Steps', icon: Footprints },
  { to: '/workouts', label: 'Log Weight', icon: Weight },
];

export default function DashboardPage() {
  const [data, setData] = useState(null);

  useEffect(() => {
    getDashboard().then(setData).catch(() => {});
  }, []);

  if (!data) {
    return <PageWrapper><p className="text-muted-foreground">Loading...</p></PageWrapper>;
  }

  const stepsPct = data.target_steps > 0 ? Math.min(100, Math.round((data.today_steps / data.target_steps) * 100)) : 0;

  return (
    <PageWrapper>
      <h1 className="text-2xl font-bold mb-6">
        Welcome back, {data.user.display_name}!
      </h1>

      {!data.user.onboarding_completed && (
        <div className="mb-6 rounded-lg border border-primary/30 bg-primary/5 p-4">
          <p className="text-sm">
            Complete your profile to set your fitness goals.{' '}
            <Link to="/settings" className="text-primary underline">Go to Settings</Link>
          </p>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4 mb-8">
        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm text-muted-foreground">Steps Today</CardTitle></CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{data.today_steps.toLocaleString()}</div>
            <div className="text-sm text-muted-foreground">/ {data.target_steps.toLocaleString()}</div>
            <div className="mt-2 h-2 rounded-full bg-secondary">
              <div className="h-full rounded-full bg-primary transition-all" style={{ width: `${stepsPct}%` }} />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm text-muted-foreground">Workout Minutes</CardTitle></CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{data.week_workout_minutes}</div>
            <div className="text-sm text-muted-foreground">this week</div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm text-muted-foreground">Mindfulness</CardTitle></CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{data.week_mindfulness_minutes}</div>
            <div className="text-sm text-muted-foreground">min this week</div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm text-muted-foreground">Weight</CardTitle></CardHeader>
          <CardContent>
            {data.latest_weight ? (
              <>
                <div className="text-2xl font-bold">{data.latest_weight.weight_kg} kg</div>
                <div className="text-sm text-muted-foreground">
                  {data.latest_weight.trend === 'down' ? '\u2193' : data.latest_weight.trend === 'up' ? '\u2191' : '\u2194'}{' '}
                  {data.latest_weight.trend_pct}%
                </div>
              </>
            ) : (
              <div className="text-sm text-muted-foreground">No data yet</div>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4 mb-8">
        {quickActions.map(({ to, label, icon: Icon }) => (
          <Link key={label} to={to}>
            <Card className="cursor-pointer hover:bg-secondary/50 transition-colors">
              <CardContent className="flex flex-col items-center gap-2 p-6">
                <Icon className="h-6 w-6 text-primary" />
                <span className="text-sm font-medium">{label}</span>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>

      <Card>
        <CardHeader><CardTitle className="text-lg">Recent Activity</CardTitle></CardHeader>
        <CardContent>
          {data.recent_activities.length === 0 ? (
            <p className="text-sm text-muted-foreground">No recent activity. Start logging!</p>
          ) : (
            <div className="space-y-3">
              {data.recent_activities.map((activity, i) => (
                <div key={i} className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <span className="text-sm font-medium">{activity.label}</span>
                  </div>
                  <span className="text-xs text-muted-foreground">{activity.date}</span>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </PageWrapper>
  );
}
