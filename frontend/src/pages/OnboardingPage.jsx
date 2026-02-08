import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '@/api/client';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';

export default function OnboardingPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    display_name: '',
    height_cm: '',
    weight_kg: '',
    gender: '',
    target_weight_kg: '',
    target_steps: '10000',
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    const data = { ...form };
    if (data.height_cm) data.height_cm = Number(data.height_cm);
    if (data.weight_kg) data.weight_kg = Number(data.weight_kg);
    if (data.target_weight_kg) data.target_weight_kg = Number(data.target_weight_kg);
    data.target_steps = Number(data.target_steps);
    await api.post('/api/users/onboard', data);
    navigate('/');
  };

  return (
    <PageWrapper className="flex items-center justify-center min-h-[80vh]">
      <Card className="w-full max-w-lg">
        <CardHeader>
          <CardTitle>Welcome to Stride!</CardTitle>
          <CardDescription>Set up your profile and goals. All fields except name are optional.</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input placeholder="Display Name" value={form.display_name} onChange={(e) => setForm({ ...form, display_name: e.target.value })} required />
            <Input type="number" placeholder="Height (cm)" value={form.height_cm} onChange={(e) => setForm({ ...form, height_cm: e.target.value })} />
            <Input type="number" placeholder="Current Weight (kg)" value={form.weight_kg} onChange={(e) => setForm({ ...form, weight_kg: e.target.value })} step="0.1" />
            <select
              value={form.gender}
              onChange={(e) => setForm({ ...form, gender: e.target.value })}
              className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
            >
              <option value="">Gender (optional)</option>
              <option value="male">Male</option>
              <option value="female">Female</option>
              <option value="other">Other</option>
              <option value="prefer_not_to_say">Prefer not to say</option>
            </select>
            <Input type="number" placeholder="Target Weight (kg)" value={form.target_weight_kg} onChange={(e) => setForm({ ...form, target_weight_kg: e.target.value })} step="0.1" />
            <Input type="number" placeholder="Target Daily Steps" value={form.target_steps} onChange={(e) => setForm({ ...form, target_steps: e.target.value })} min="1" />
            <div className="flex gap-2 justify-end">
              <Button variant="ghost" type="button" onClick={() => navigate('/')}>Skip</Button>
              <Button type="submit">Complete Setup</Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </PageWrapper>
  );
}
