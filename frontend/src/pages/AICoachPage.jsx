import { useState, useEffect, useRef } from 'react';
import { checkAvailability, startSession, sendMessage, listSessions, getSession } from '@/api/aiCoach';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';

export default function AICoachPage() {
  const [availability, setAvailability] = useState(null);
  const [activeSession, setActiveSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [pastSessions, setPastSessions] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    checkAvailability().then(setAvailability).catch(() => {});
    listSessions().then((d) => setPastSessions(d.items)).catch(() => {});
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleStart = async () => {
    setLoading(true);
    try {
      const data = await startSession();
      setActiveSession(data.chat_session_id);
      setMessages([{ role: 'assistant', content: data.initial_message }]);
      setAvailability({ ...availability, available: false });
    } catch (err) {
      const detail = err.response?.data?.detail || 'Failed to start session';
      setMessages([{ role: 'assistant', content: detail }]);
    } finally {
      setLoading(false);
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || !activeSession) return;
    const userMsg = input.trim();
    setInput('');
    setMessages((prev) => [...prev, { role: 'user', content: userMsg }]);
    setLoading(true);
    try {
      const res = await sendMessage({ chat_session_id: activeSession, content: userMsg });
      setMessages((prev) => [...prev, { role: 'assistant', content: res.content }]);
    } catch {
      setMessages((prev) => [...prev, { role: 'assistant', content: 'Sorry, something went wrong.' }]);
    } finally {
      setLoading(false);
    }
  };

  const viewPastSession = async (id) => {
    const data = await getSession(id);
    setActiveSession(null);
    setMessages(data.messages.map((m) => ({ role: m.role, content: m.content })));
  };

  return (
    <PageWrapper>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">AI Coach</h1>
        <div className="text-sm text-muted-foreground">
          {availability?.available
            ? 'Session available now'
            : availability
            ? `Next session in ${availability.days_remaining} days`
            : ''}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <Card className="flex flex-col" style={{ minHeight: '500px' }}>
            <CardContent className="flex-1 overflow-y-auto p-6 space-y-4">
              {messages.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-full text-center">
                  <p className="text-muted-foreground mb-4">
                    Start a session with your AI Coach to review your progress and get personalized advice.
                  </p>
                  <Button onClick={handleStart} disabled={loading || !availability?.available}>
                    {loading ? 'Starting...' : 'Start New Session'}
                  </Button>
                </div>
              ) : (
                messages.map((msg, i) => (
                  <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div
                      className={`max-w-[80%] rounded-lg px-4 py-3 text-sm ${
                        msg.role === 'user'
                          ? 'bg-primary text-primary-foreground'
                          : 'bg-secondary'
                      }`}
                    >
                      <pre className="whitespace-pre-wrap font-sans">{msg.content}</pre>
                    </div>
                  </div>
                ))
              )}
              <div ref={messagesEndRef} />
            </CardContent>

            {activeSession && (
              <div className="border-t p-4">
                <form onSubmit={handleSend} className="flex gap-2">
                  <Input
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Type your message..."
                    disabled={loading}
                  />
                  <Button type="submit" disabled={loading || !input.trim()}>Send</Button>
                </form>
              </div>
            )}
          </Card>
        </div>

        <div>
          <Card>
            <CardHeader><CardTitle className="text-lg">Past Sessions</CardTitle></CardHeader>
            <CardContent>
              {pastSessions.length === 0 ? (
                <p className="text-sm text-muted-foreground">No past sessions.</p>
              ) : (
                <div className="space-y-2">
                  {pastSessions.map((s) => (
                    <button
                      key={s.chat_session_id}
                      onClick={() => viewPastSession(s.chat_session_id)}
                      className="w-full text-left rounded-lg border p-3 hover:bg-secondary/50 transition-colors"
                    >
                      <div className="text-sm font-medium">{s.started_at?.slice(0, 10)}</div>
                      <div className="text-xs text-muted-foreground">{s.summary || `${s.message_count} messages`}</div>
                    </button>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </PageWrapper>
  );
}
