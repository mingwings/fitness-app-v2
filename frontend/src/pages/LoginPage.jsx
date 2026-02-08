import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/hooks/useAuth';
import { getUsers } from '@/api/auth';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card';

export default function LoginPage() {
  const [users, setUsers] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(false);
  const { login, user } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    if (user) navigate('/');
  }, [user, navigate]);

  useEffect(() => {
    getUsers().then(setUsers).catch(() => {});
  }, []);

  const handleLogin = async () => {
    if (!selectedId) return;
    setLoading(true);
    try {
      await login(selectedId);
      navigate('/');
    } catch {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <CardTitle className="text-3xl font-bold text-primary">Stride</CardTitle>
          <CardDescription>Select your profile to continue</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            {users.map((u) => (
              <button
                key={u.user_id}
                onClick={() => setSelectedId(u.user_id)}
                className={`w-full rounded-lg border p-3 text-left transition-colors ${
                  selectedId === u.user_id
                    ? 'border-primary bg-primary/10'
                    : 'border-border hover:bg-secondary'
                }`}
              >
                <div className="font-medium">{u.display_name}</div>
                <div className="text-sm text-muted-foreground">{u.email}</div>
              </button>
            ))}
          </div>
          <Button onClick={handleLogin} disabled={!selectedId || loading} className="w-full">
            {loading ? 'Logging in...' : 'Continue'}
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
