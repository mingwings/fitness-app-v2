import { useState, useEffect } from 'react';
import api from '@/api/client';
import { getWearableStatus, testAllConnectivity, getConnections, disconnectProvider, syncProvider } from '@/api/wearables';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { useToast } from '@/components/ui/toast';
import { Wifi, WifiOff, RefreshCw, Unplug, Activity, CheckCircle2, AlertCircle } from 'lucide-react';

/* ── Wearable provider icons (simple text fallback) ── */
const providerMeta = {
  garmin: { label: 'Garmin', color: '#007CC3' },
  fitbit: { label: 'Fitbit', color: '#00B0B9' },
  whoop: { label: 'WHOOP', color: '#FF3D00' },
};

function WearablesSection() {
  const [status, setStatus] = useState(null);
  const [connections, setConnections] = useState(null);
  const [testing, setTesting] = useState(false);
  const [testResults, setTestResults] = useState(null);
  const [syncing, setSyncing] = useState({});
  const toast = useToast();

  useEffect(() => {
    getWearableStatus().then(setStatus).catch(() => {});
  }, []);

  useEffect(() => {
    if (status?.enabled) {
      getConnections().then(setConnections).catch(() => {});
    }
  }, [status]);

  const handleTestConnectivity = async () => {
    setTesting(true);
    setTestResults(null);
    try {
      const results = await testAllConnectivity();
      setTestResults(results);
    } catch (e) {
      setTestResults({ error: 'Failed to test connectivity' });
    }
    setTesting(false);
  };

  const handleSync = async (provider) => {
    setSyncing((s) => ({ ...s, [provider]: true }));
    try {
      await syncProvider(provider);
      const updated = await getConnections();
      setConnections(updated);
    } catch (err) {
      toast.error(err?.response?.data?.detail || `Failed to sync ${provider}`);
    }
    setSyncing((s) => ({ ...s, [provider]: false }));
  };

  const handleDisconnect = async (provider) => {
    try {
      await disconnectProvider(provider);
      const updated = await getConnections();
      setConnections(updated);
    } catch (err) {
      toast.error(err?.response?.data?.detail || `Failed to disconnect ${provider}`);
    }
  };

  if (!status) return null;

  if (!status.enabled) {
    return (
      <Card className="border-dashed border-muted-foreground/30">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Activity className="h-5 w-5" />
            Wearable Sync
          </CardTitle>
          <CardDescription>
            Wearable device sync is currently <span className="text-yellow-500 font-medium">disabled</span>.
            Set <code className="text-xs bg-secondary px-1.5 py-0.5 rounded">WEARABLE_SYNC_ENABLED=true</code> in
            the server <code className="text-xs bg-secondary px-1.5 py-0.5 rounded">.env</code> file to enable.
          </CardDescription>
        </CardHeader>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <Activity className="h-5 w-5" />
              Wearable Sync
            </CardTitle>
            <CardDescription className="mt-1">
              Connect fitness devices to import activity data automatically.
            </CardDescription>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={handleTestConnectivity}
            disabled={testing}
          >
            {testing ? (
              <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
            ) : (
              <Wifi className="h-4 w-4 mr-2" />
            )}
            Test Connectivity
          </Button>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Connectivity test results */}
        {testResults && !testResults.error && (
          <div className="rounded-lg border p-4 space-y-2">
            <div className="flex items-center gap-2 text-sm font-medium mb-2">
              {testResults.all_reachable ? (
                <>
                  <Wifi className="h-4 w-4 text-green-500" />
                  <span className="text-green-500">All APIs reachable from this network</span>
                </>
              ) : (
                <>
                  <WifiOff className="h-4 w-4 text-yellow-500" />
                  <span className="text-yellow-500">Some APIs are unreachable</span>
                </>
              )}
            </div>
            {Object.entries(testResults.providers || {}).map(([provider, result]) => (
              <div key={provider} className="flex items-center justify-between text-sm">
                <span style={{ color: providerMeta[provider]?.color }}>
                  {providerMeta[provider]?.label || provider}
                </span>
                <span className={result.reachable ? 'text-green-500' : 'text-red-400'}>
                  {result.reachable
                    ? `OK (${result.latency_ms}ms)`
                    : result.error || 'Unreachable'}
                </span>
              </div>
            ))}
          </div>
        )}
        {testResults?.error && (
          <div className="rounded-lg border border-red-500/30 p-3 text-sm text-red-400">
            {testResults.error}
          </div>
        )}

        {/* Provider cards */}
        <div className="space-y-3">
          {Object.entries(providerMeta).map(([provider, meta]) => {
            const conn = connections?.[provider];
            const isConnected = conn?.status === 'connected';
            const hasError = conn?.status === 'error';
            const configured = status.providers?.[provider]?.configured;

            return (
              <div
                key={provider}
                className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-secondary/30"
              >
                <div className="flex items-center gap-3">
                  <div
                    className="flex h-10 w-10 items-center justify-center rounded-full text-xs font-bold text-white"
                    style={{ backgroundColor: meta.color }}
                  >
                    {meta.label[0]}
                  </div>
                  <div>
                    <div className="text-sm font-medium">{meta.label}</div>
                    <div className="text-xs text-muted-foreground">
                      {!configured && 'Credentials not configured'}
                      {configured && !isConnected && !hasError && 'Not connected'}
                      {isConnected && (
                        <>
                          Connected
                          {conn.last_sync_at && (
                            <> &middot; Last sync: {conn.last_sync_at.slice(0, 16).replace('T', ' ')}</>
                          )}
                        </>
                      )}
                      {hasError && (
                        <span className="text-red-400">Error: {conn.last_error || 'Unknown'}</span>
                      )}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {isConnected && (
                    <>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleSync(provider)}
                        disabled={syncing[provider]}
                      >
                        {syncing[provider] ? (
                          <RefreshCw className="h-3 w-3 animate-spin" />
                        ) : (
                          'Sync'
                        )}
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleDisconnect(provider)}
                      >
                        <Unplug className="h-3 w-3" />
                      </Button>
                    </>
                  )}
                  {!isConnected && configured && (
                    <span className="text-xs text-muted-foreground">
                      OAuth flow required
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}

/* ── Main Settings Page ── */
export default function SettingsPage() {
  const [profile, setProfile] = useState(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [saveError, setSaveError] = useState('');

  useEffect(() => {
    api.get('/api/users/me').then((r) => setProfile(r.data)).catch(() => {});
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSaveError('');
    try {
      const data = { ...profile };
      if (data.height_cm) data.height_cm = Number(data.height_cm);
      if (data.weight_kg) data.weight_kg = Number(data.weight_kg);
      if (data.target_weight_kg) data.target_weight_kg = Number(data.target_weight_kg);
      if (data.target_steps) data.target_steps = Number(data.target_steps);
      if (data.target_workout_minutes) data.target_workout_minutes = Number(data.target_workout_minutes);
      if (data.target_mindfulness_minutes) data.target_mindfulness_minutes = Number(data.target_mindfulness_minutes);
      delete data.user_id;
      delete data.email;
      delete data.onboarding_completed;
      delete data.team_name;
      await api.put('/api/users/me', data);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch (err) {
      setSaveError(err?.response?.data?.detail || 'Failed to save. Please try again.');
    }
    setSaving(false);
  };

  if (!profile) return <PageWrapper><p className="text-muted-foreground">Loading...</p></PageWrapper>;

  return (
    <PageWrapper>
      <h1 className="text-2xl font-bold mb-6">Settings</h1>

      <div className="space-y-6">
        <Card>
          <CardHeader><CardTitle>Profile & Goals</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={handleSave} className="space-y-4">
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Display Name</label>
                <Input value={profile.display_name || ''} onChange={(e) => setProfile({ ...profile, display_name: e.target.value })} />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Height (cm)</label>
                <Input type="number" value={profile.height_cm || ''} onChange={(e) => setProfile({ ...profile, height_cm: e.target.value })} />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Current Weight (kg)</label>
                <Input type="number" step="0.1" value={profile.weight_kg || ''} onChange={(e) => setProfile({ ...profile, weight_kg: e.target.value })} />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Target Weight (kg)</label>
                <Input type="number" step="0.1" value={profile.target_weight_kg || ''} onChange={(e) => setProfile({ ...profile, target_weight_kg: e.target.value })} />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Target Daily Steps</label>
                <Input type="number" value={profile.target_steps || ''} onChange={(e) => setProfile({ ...profile, target_steps: e.target.value })} />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Daily Workout Goal (minutes)</label>
                <Input type="number" value={profile.target_workout_minutes || ''} onChange={(e) => setProfile({ ...profile, target_workout_minutes: e.target.value })} />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Daily Mindfulness Goal (minutes)</label>
                <Input type="number" value={profile.target_mindfulness_minutes || ''} onChange={(e) => setProfile({ ...profile, target_mindfulness_minutes: e.target.value })} />
              </div>
              <div>
                <label className="text-xs text-muted-foreground mb-1 block">Unit Preference</label>
                <select
                  value={profile.unit_preference || 'metric'}
                  onChange={(e) => setProfile({ ...profile, unit_preference: e.target.value })}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                >
                  <option value="metric">Metric (kg, cm)</option>
                  <option value="imperial">Imperial (lbs, ft)</option>
                </select>
              </div>
              {saveError && (
                <div className="flex items-center gap-2 rounded-lg border border-red-500/30 bg-red-500/5 px-3 py-2 text-sm text-red-400">
                  <AlertCircle className="h-4 w-4 shrink-0" />
                  {saveError}
                </div>
              )}
              <div className="flex gap-2 items-center">
                <Button type="submit" disabled={saving}>{saving ? 'Saving...' : 'Save Changes'}</Button>
                {saved && (
                  <span className="flex items-center gap-1 text-sm text-green-500">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Saved!
                  </span>
                )}
              </div>
            </form>
          </CardContent>
        </Card>

        <WearablesSection />
      </div>
    </PageWrapper>
  );
}
