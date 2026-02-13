import { useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '@/hooks/useAuth';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card';

const ERROR_MESSAGES = {
  invalid_state: 'Login session expired. Please try again.',
  token_exchange_failed: 'Could not complete login with Confluence. Please try again.',
  profile_fetch_failed: 'Could not retrieve your Confluence profile. Please try again.',
  missing_account_id: 'Your Confluence account could not be identified.',
  missing_code: 'Authorization was not completed. Please try again.',
  access_denied: 'Access was denied. Please try again.',
};

export default function LoginPage() {
  const { loginWithConfluence, user } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const error = searchParams.get('error');

  useEffect(() => {
    if (user) navigate('/');
  }, [user, navigate]);

  return (
    <div className="flex min-h-screen items-center justify-center">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <CardTitle className="text-3xl font-bold text-primary">Stride</CardTitle>
          <CardDescription>Sign in with your Confluence account to continue</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {error && (
            <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-3 text-sm text-destructive">
              {ERROR_MESSAGES[error] || 'An error occurred during login. Please try again.'}
            </div>
          )}
          <Button onClick={loginWithConfluence} className="w-full">
            Sign in with Confluence
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
