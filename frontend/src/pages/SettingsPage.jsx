import { useState, useEffect } from 'react';
import api from '@/api/client';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';

export default function SettingsPage() {
  const [profile, setProfile] = useState(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    api.get('/api/users/me').then((r) => setProfile(r.data)).catch(() => {});
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    const data = { ...profile };
    if (data.height_cm) data.height_cm = Number(data.height_cm);
    if (data.weight_kg) data.weight_kg = Number(data.weight_kg);
    if (data.target_weight_kg) data.target_weight_kg = Number(data.target_weight_kg);
    if (data.target_steps) data.target_steps = Number(data.target_steps);
    delete data.user_id;
    delete data.email;
    delete data.onboarding_completed;
    delete data.team_name;
    await api.put('/api/users/me', data);
    setSaving(false);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  if (!profile) return <PageWrapper><p className="text-muted-foreground">Loading...</p></PageWrapper>;

  return (
    <PageWrapper>
      <h1 className="text-2xl font-bold mb-6">Settings</h1>

      <Card className="max-w-lg">
        <CardHeader><CardTitle>Profile & Goals</CardTitle></CardHeader>
        <CardContent>
          <form onSubmit={handleSave} className="space-y-4">
            <div>
              <label className="text-sm text-muted-foreground">Display Name</label>
              <Input value={profile.display_name || ''} onChange={(e) => setProfile({ ...profile, display_name: e.target.value })} />
            </div>
            <div>
              <label className="text-sm text-muted-foreground">Height (cm)</label>
              <Input type="number" value={profile.height_cm || ''} onChange={(e) => setProfile({ ...profile, height_cm: e.target.value })} />
            </div>
            <div>
              <label className="text-sm text-muted-foreground">Current Weight (kg)</label>
              <Input type="number" step="0.1" value={profile.weight_kg || ''} onChange={(e) => setProfile({ ...profile, weight_kg: e.target.value })} />
            </div>
            <div>
              <label className="text-sm text-muted-foreground">Target Weight (kg)</label>
              <Input type="number" step="0.1" value={profile.target_weight_kg || ''} onChange={(e) => setProfile({ ...profile, target_weight_kg: e.target.value })} />
            </div>
            <div>
              <label className="text-sm text-muted-foreground">Target Daily Steps</label>
              <Input type="number" value={profile.target_steps || ''} onChange={(e) => setProfile({ ...profile, target_steps: e.target.value })} />
            </div>
            <div>
              <label className="text-sm text-muted-foreground">Unit Preference</label>
              <select
                value={profile.unit_preference || 'metric'}
                onChange={(e) => setProfile({ ...profile, unit_preference: e.target.value })}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
              >
                <option value="metric">Metric (kg, cm)</option>
                <option value="imperial">Imperial (lbs, ft)</option>
              </select>
            </div>
            <div className="flex gap-2 items-center">
              <Button type="submit" disabled={saving}>{saving ? 'Saving...' : 'Save Changes'}</Button>
              {saved && <span className="text-sm text-green-500">Saved!</span>}
            </div>
          </form>
        </CardContent>
      </Card>
    </PageWrapper>
  );
}
