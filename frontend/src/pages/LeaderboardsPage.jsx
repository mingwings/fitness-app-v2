import { useState, useEffect } from 'react';
import { getLeaderboard, getTeams } from '@/api/leaderboards';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

const TABS = ['workouts', 'mindfulness', 'steps'];
const PERIODS = ['week', 'month', 'all_time'];

export default function LeaderboardsPage() {
  const [tab, setTab] = useState('workouts');
  const [period, setPeriod] = useState('week');
  const [teamId, setTeamId] = useState(null);
  const [teams, setTeams] = useState([]);
  const [data, setData] = useState(null);

  useEffect(() => { getTeams().then(setTeams).catch(() => {}); }, []);

  useEffect(() => {
    const params = { period };
    if (teamId) params.team_id = teamId;
    getLeaderboard(tab, params).then(setData).catch(() => {});
  }, [tab, period, teamId]);

  const unitLabel = tab === 'steps' ? 'Steps' : 'Minutes';

  return (
    <PageWrapper>
      <h1 className="text-2xl font-bold mb-6">Leaderboards</h1>

      <div className="flex flex-wrap gap-4 mb-6">
        <div className="flex gap-1 rounded-lg bg-secondary p-1">
          {TABS.map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`px-3 py-1.5 text-sm rounded-md transition-colors ${tab === t ? 'bg-primary text-primary-foreground' : 'text-muted-foreground hover:text-foreground'}`}
            >
              {t.charAt(0).toUpperCase() + t.slice(1)}
            </button>
          ))}
        </div>

        <select
          value={period}
          onChange={(e) => setPeriod(e.target.value)}
          className="rounded-md border border-input bg-background px-3 py-1.5 text-sm"
        >
          {PERIODS.map((p) => (
            <option key={p} value={p}>{p === 'all_time' ? 'All Time' : p === 'week' ? 'This Week' : 'This Month'}</option>
          ))}
        </select>

        <select
          value={teamId || ''}
          onChange={(e) => setTeamId(e.target.value ? Number(e.target.value) : null)}
          className="rounded-md border border-input bg-background px-3 py-1.5 text-sm"
        >
          <option value="">All Teams</option>
          {teams.map((t) => (
            <option key={t.team_id} value={t.team_id}>{t.name}</option>
          ))}
        </select>
      </div>

      {data && (
        <Card>
          <CardContent className="p-0">
            <table className="w-full">
              <thead>
                <tr className="border-b text-left text-sm text-muted-foreground">
                  <th className="px-6 py-3 w-16">#</th>
                  <th className="px-6 py-3">Name</th>
                  <th className="px-6 py-3">Team</th>
                  <th className="px-6 py-3 text-right">{unitLabel}</th>
                </tr>
              </thead>
              <tbody>
                {data.entries.map((entry) => (
                  <tr
                    key={entry.user_id}
                    className={`border-b transition-colors ${entry.is_current_user ? 'bg-primary/10' : 'hover:bg-secondary/50'}`}
                  >
                    <td className="px-6 py-3 font-medium">
                      {entry.rank <= 3 ? ['', '\uD83E\uDD47', '\uD83E\uDD48', '\uD83E\uDD49'][entry.rank] : entry.rank}
                    </td>
                    <td className="px-6 py-3 font-medium">
                      {entry.display_name}
                      {entry.is_current_user && <span className="ml-2 text-xs text-primary">(you)</span>}
                    </td>
                    <td className="px-6 py-3 text-muted-foreground">{entry.team_name || '-'}</td>
                    <td className="px-6 py-3 text-right font-medium">{entry.total.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </CardContent>
        </Card>
      )}
    </PageWrapper>
  );
}
