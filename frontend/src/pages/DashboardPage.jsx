import { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { getDashboard } from '@/api/dashboard';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { CircularProgress } from '@/components/ui/circular-progress';
import { useToast } from '@/components/ui/toast';
import QuickLogModal from '@/components/QuickLogModal';
import {
  Dumbbell,
  Brain,
  Footprints,
  Scale,
  ChevronDown,
  TrendingDown,
  TrendingUp,
  Minus,
  Activity,
  BarChart3,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ReferenceLine,
  ResponsiveContainer,
} from 'recharts';

/* ── Premium chart tooltip ── */
function GlassTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div
      className="rounded-xl border border-white/10 px-4 py-3"
      style={{
        background: 'rgba(20, 20, 30, 0.75)',
        backdropFilter: 'blur(16px)',
        WebkitBackdropFilter: 'blur(16px)',
        boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
      }}
    >
      <p className="mb-1 text-xs font-semibold text-white/90">{label}</p>
      {payload.map((entry) => (
        <p key={entry.dataKey} className="text-xs" style={{ color: entry.color }}>
          {entry.name}: <span className="font-bold">{entry.value} min</span>
        </p>
      ))}
    </div>
  );
}

/* ── Chart legend ── */
function ChartLegend({ payload }) {
  if (!payload?.length) return null;
  return (
    <div className="flex items-center justify-center gap-6 pt-2">
      {payload.map((entry) => (
        <div key={entry.value} className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: entry.color }} />
          <span className="text-xs text-muted-foreground">{entry.value}</span>
        </div>
      ))}
    </div>
  );
}

/* ── Log dropdown ── */
const logActions = [
  { type: 'workout', label: 'Workout', icon: Dumbbell },
  { type: 'mindfulness', label: 'Mindfulness', icon: Brain },
  { type: 'steps', label: 'Steps', icon: Footprints },
  { type: 'weight', label: 'Weight', icon: Scale },
];

function LogDropdown() {
  const [open, setOpen] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [modalType, setModalType] = useState(null);
  const ref = useRef(null);

  useEffect(() => {
    const handler = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  const handleSelect = (type) => {
    setOpen(false);
    setModalType(type);
    setModalOpen(true);
  };

  return (
    <>
      <div className="relative" ref={ref}>
        <button
          onClick={() => setOpen(!open)}
          className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-medium text-primary-foreground transition-all hover:bg-primary/80 hover:shadow-lg hover:shadow-primary/25 active:scale-[0.97]"
        >
          Log Activity
          <ChevronDown className={`h-4 w-4 transition-transform ${open ? 'rotate-180' : ''}`} />
        </button>
        {open && (
          <div
            className="absolute right-0 z-50 mt-2 w-48 overflow-hidden rounded-xl border border-white/10 py-1"
            style={{
              background: 'rgba(20, 20, 30, 0.85)',
              backdropFilter: 'blur(16px)',
              boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
            }}
          >
            {logActions.map(({ type, label, icon: Icon }) => (
              <button
                key={label}
                onClick={() => handleSelect(type)}
                className="flex w-full items-center gap-3 px-4 py-2.5 text-sm text-white/90 transition-colors hover:bg-white/10"
              >
                <Icon className="h-4 w-4 text-primary" />
                {label}
              </button>
            ))}
          </div>
        )}
      </div>
      <QuickLogModal open={modalOpen} onOpenChange={setModalOpen} initialType={modalType} />
    </>
  );
}

/* ── Activity type icon helper ── */
function ActivityIcon({ type }) {
  const map = { workout: Dumbbell, strength: Dumbbell, mindfulness: Brain, steps: Footprints, weight: Scale };
  const Icon = map[type] || Activity;
  return <Icon className="h-4 w-4 text-primary" />;
}

/* ── Gradient IDs ── */
const WORKOUT_GRADIENT = 'workoutGrad';
const MINDFULNESS_GRADIENT = 'mindfulnessGrad';

/* ── Main Dashboard ── */
export default function DashboardPage() {
  const [data, setData] = useState(null);
  const [chartVisible, setChartVisible] = useState(false);
  const [loadError, setLoadError] = useState(false);
  const toast = useToast();

  const loadDashboard = () => {
    getDashboard()
      .then((d) => {
        setData(d);
        setTimeout(() => setChartVisible(true), 200);
      })
      .catch(() => {
        setLoadError(true);
        toast.error('Failed to load dashboard data');
      });
  };

  useEffect(loadDashboard, []);

  useEffect(() => {
    const handler = () => loadDashboard();
    window.addEventListener('quicklog-saved', handler);
    return () => window.removeEventListener('quicklog-saved', handler);
  }, []);

  if (!data) {
    return (
      <PageWrapper>
        <div className="flex min-h-[60vh] flex-col items-center justify-center gap-3">
          {loadError ? (
            <>
              <Activity className="h-10 w-10 text-muted-foreground" />
              <p className="text-sm text-muted-foreground">Could not load dashboard</p>
              <button
                onClick={() => window.location.reload()}
                className="text-sm text-primary hover:underline"
              >
                Try again
              </button>
            </>
          ) : (
            <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
          )}
        </div>
      </PageWrapper>
    );
  }

  const stepsPct = data.target_steps > 0
    ? Math.min(100, Math.round((data.today_steps / data.target_steps) * 100))
    : 0;

  const trendIcon =
    data.latest_weight?.trend === 'down' ? TrendingDown :
    data.latest_weight?.trend === 'up' ? TrendingUp : Minus;
  const TrendIcon = trendIcon;

  return (
    <PageWrapper>
      {/* ── Header ── */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Welcome back, {data.user.display_name}!</h1>
          {!data.user.onboarding_completed && (
            <p className="mt-1 text-sm text-muted-foreground">
              Complete your profile to set goals.{' '}
              <Link to="/settings" className="text-primary underline hover:text-primary/80">
                Go to Settings
              </Link>
            </p>
          )}
        </div>
        <LogDropdown />
      </div>

      {/* ── Bar Chart — top half ── */}
      <Card className="mb-6 overflow-hidden">
        <CardHeader className="pb-2">
          <CardTitle className="text-lg">Activity — Last 7 Days</CardTitle>
        </CardHeader>
        <CardContent>
          {(!data.daily_chart || data.daily_chart.every((d) => !d.workout && !d.mindfulness)) ? (
            <div className="flex flex-col items-center gap-2 py-12 text-muted-foreground">
              <BarChart3 className="h-8 w-8" />
              <p className="text-sm">Log activities to see your weekly chart</p>
            </div>
          ) : (
          <div style={{ width: '100%', height: 320, opacity: chartVisible ? 1 : 0, transition: 'opacity 600ms ease-out' }}>
            <ResponsiveContainer>
              <BarChart
                data={data.daily_chart || []}
                margin={{ top: 10, right: 10, left: -10, bottom: 0 }}
                barGap={4}
              >
                <defs>
                  <linearGradient id={WORKOUT_GRADIENT} x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#0018A8" stopOpacity={1} />
                    <stop offset="100%" stopColor="#0018A8" stopOpacity={0.4} />
                  </linearGradient>
                  <linearGradient id={MINDFULNESS_GRADIENT} x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#10B981" stopOpacity={1} />
                    <stop offset="100%" stopColor="#10B981" stopOpacity={0.4} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" strokeOpacity={0.6} vertical={false} />
                <XAxis
                  dataKey="day"
                  tick={{ fill: '#9ca3af', fontSize: 12 }}
                  axisLine={{ stroke: '#2a2a2a' }}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fill: '#9ca3af', fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                  label={{ value: 'Minutes', angle: -90, position: 'insideLeft', fill: '#6b7280', fontSize: 11, dy: 30 }}
                />
                <Tooltip content={<GlassTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
                <Legend content={<ChartLegend />} />
                <Bar
                  dataKey="workout"
                  name="Workout"
                  fill={`url(#${WORKOUT_GRADIENT})`}
                  radius={[6, 6, 0, 0]}
                  animationDuration={1000}
                  animationEasing="ease-out"
                  animationBegin={0}
                />
                <Bar
                  dataKey="mindfulness"
                  name="Mindfulness"
                  fill={`url(#${MINDFULNESS_GRADIENT})`}
                  radius={[6, 6, 0, 0]}
                  animationDuration={1000}
                  animationEasing="ease-out"
                  animationBegin={200}
                />
                {data.target_workout_minutes > 0 && (
                  <ReferenceLine
                    y={data.target_workout_minutes}
                    stroke="#0018A8"
                    strokeDasharray="6 4"
                    strokeOpacity={0.7}
                    label={{ value: `Workout goal (${data.target_workout_minutes}m)`, position: 'right', fill: '#6b7280', fontSize: 10 }}
                  />
                )}
                {data.target_mindfulness_minutes > 0 && (
                  <ReferenceLine
                    y={data.target_mindfulness_minutes}
                    stroke="#10B981"
                    strokeDasharray="6 4"
                    strokeOpacity={0.7}
                    label={{ value: `Mindfulness goal (${data.target_mindfulness_minutes}m)`, position: 'right', fill: '#6b7280', fontSize: 10 }}
                  />
                )}
              </BarChart>
            </ResponsiveContainer>
          </div>
          )}
        </CardContent>
      </Card>

      {/* ── Circular Stats ── */}
      <div className="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Card className="group transition-all hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5">
          <CardContent className="flex flex-col items-center py-6">
            <CircularProgress
              value={data.today_steps}
              max={data.target_steps}
              displayValue={data.today_steps.toLocaleString()}
              label="Steps Today"
              color="hsl(228, 100%, 33%)"
            />
            <span className="mt-1 text-xs text-muted-foreground">
              / {data.target_steps.toLocaleString()} goal
            </span>
          </CardContent>
        </Card>

        <Card className="group transition-all hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5">
          <CardContent className="flex flex-col items-center py-6">
            <CircularProgress
              value={data.week_workout_minutes}
              max={(data.target_workout_minutes || 30) * 7}
              displayValue={`${data.week_workout_minutes}`}
              label="Workout Min"
              color="#10B981"
            />
            <span className="mt-1 text-xs text-muted-foreground">
              / {(data.target_workout_minutes || 30) * 7}m weekly goal
            </span>
          </CardContent>
        </Card>

        <Card className="group transition-all hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5">
          <CardContent className="flex flex-col items-center py-6">
            <CircularProgress
              value={data.week_mindfulness_minutes}
              max={(data.target_mindfulness_minutes || 15) * 7}
              displayValue={`${data.week_mindfulness_minutes}`}
              label="Mindfulness"
              color="#8B5CF6"
            />
            <span className="mt-1 text-xs text-muted-foreground">
              / {(data.target_mindfulness_minutes || 15) * 7}m weekly goal
            </span>
          </CardContent>
        </Card>

        <Card className="group transition-all hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5">
          <CardContent className="flex flex-col items-center justify-center py-6">
            {data.latest_weight ? (
              <div className="flex flex-col items-center gap-1">
                <Scale className="h-8 w-8 text-muted-foreground mb-1" />
                <span className="text-2xl font-bold">{data.latest_weight.weight_kg} kg</span>
                <div className="flex items-center gap-1 text-xs text-muted-foreground">
                  <TrendIcon className="h-3.5 w-3.5" />
                  <span>{data.latest_weight.trend_pct}%</span>
                </div>
                <span className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
                  Weight
                </span>
              </div>
            ) : (
              <div className="flex flex-col items-center gap-2 text-muted-foreground">
                <Scale className="h-8 w-8" />
                <span className="text-sm">No data yet</span>
                <span className="text-xs font-medium uppercase tracking-wider">Weight</span>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* ── Recent Activity ── */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Recent Activity</CardTitle>
        </CardHeader>
        <CardContent>
          {data.recent_activities.length === 0 ? (
            <div className="flex flex-col items-center gap-2 py-6 text-muted-foreground">
              <Activity className="h-8 w-8" />
              <p className="text-sm">No recent activity</p>
              <p className="text-xs">Use the + button to log your first activity</p>
            </div>
          ) : (
            <div className="space-y-2">
              {data.recent_activities.map((activity, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-secondary/40"
                >
                  <div className="flex items-center gap-3">
                    <ActivityIcon type={activity.type} />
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
