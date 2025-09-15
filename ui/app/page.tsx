'use client';

import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import Link from 'next/link';
import { useEffect, useState } from 'react';
import { CopyField } from '@/components/ui/copy-field';
import { PenTool, Users, Settings, Clock, Sparkles, BookOpen, Zap, AlertCircle } from 'lucide-react';
import { useClerkApi } from '@/lib/clerk-utils';
import { ClerkProtectedRoute } from '../components/ClerkProtectedRoute';

function HomeContent() {
  const { apiCall, isAuthenticated } = useClerkApi();
  const [recentHistory, setRecentHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchRecentHistory = async () => {
      if (!isAuthenticated) {
        setLoading(false);
        return;
      }

      try {
        setError(null);
        const data = await apiCall('/history?sort=desc');
        setRecentHistory(Array.isArray(data.history) ? data.history.slice(0, 2) : []);
      } catch (error) {
        console.error('Failed to fetch recent history:', error);
        setError('Failed to load recent stories');
        setRecentHistory([]);
      } finally {
        setLoading(false);
      }
    };

    fetchRecentHistory();
  }, [apiCall, isAuthenticated]);

  return (
    <main className="min-h-screen">
      {/* Hero Section */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-techno/5 to-gold/5"></div>
        <div className="container mx-auto px-4 sm:px-6 py-12 sm:py-16 lg:py-20 relative">
          <div className="max-w-4xl mx-auto text-center">
            <div className="inline-flex items-center gap-2 glass-card px-3 sm:px-4 py-2 mb-4 sm:mb-6 rounded-full">
              <Sparkles className="w-4 h-4 text-gold" />
              <span className="text-xs sm:text-sm font-medium text-techno">AI-Powered Storytelling</span>
            </div>
            
            <h1 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl xl:text-7xl font-black mb-4 sm:mb-6 leading-tight">
              <span className="text-techno">Create Amazing</span><br />
              <span className="bg-gradient-to-r from-gold to-yellow-400 bg-clip-text text-transparent">Stories</span>
            </h1>
            
            <p className="text-base sm:text-lg lg:text-xl text-techno/70 mb-6 sm:mb-8 max-w-2xl mx-auto px-4">
              Unleash your creativity with KarigorAI's character-driven storytelling engine. 
              Generate compelling narratives in seconds.
            </p>
            
            <div className="flex flex-col sm:flex-row gap-3 sm:gap-4 justify-center px-4">
              <Link href="/generate">
                <Button size="lg" variant="gold" className="group h-11 sm:h-12 px-6 sm:px-8 w-full sm:w-auto">
                  <PenTool className="w-4 sm:w-5 h-4 sm:h-5 mr-2 group-hover:rotate-12 transition-transform" />
                  Start Creating
                </Button>
              </Link>
              <Link href="/characters">
                <Button size="lg" variant="outline" className="h-11 sm:h-12 px-6 sm:px-8 glass-border w-full sm:w-auto">
                  <Users className="w-4 sm:w-5 h-4 sm:h-5 mr-2" />
                  Explore Characters
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Quick Actions */}
      <section className="container mx-auto px-4 sm:px-6 py-8 sm:py-12">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6 max-w-6xl mx-auto">
          <Card className="glass group hover:shadow-xl hover:scale-105 transition-all duration-300 border-white/20">
            <CardHeader className="pb-3">
              <div className="w-10 sm:w-12 h-10 sm:h-12 bg-gradient-to-br from-gold/20 to-gold/10 rounded-xl flex items-center justify-center mb-3 group-hover:scale-110 transition-transform">
                <PenTool className="w-5 sm:w-6 h-5 sm:h-6 text-gold" />
              </div>
              <CardTitle className="text-base sm:text-lg text-techno">Generate Stories</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs sm:text-sm text-techno/70 mb-3 sm:mb-4">Create compelling narratives with AI-powered characters</p>
              <Link href="/generate">
                <Button variant="ghost" size="sm" className="w-full text-gold hover:bg-gold/10 text-xs sm:text-sm">
                  Start Writing <Zap className="w-3 sm:w-4 h-3 sm:h-4 ml-2" />
                </Button>
              </Link>
            </CardContent>
          </Card>

          <Card className="glass group hover:shadow-xl hover:scale-105 transition-all duration-300 border-white/20">
            <CardHeader className="pb-3">
              <div className="w-10 sm:w-12 h-10 sm:h-12 bg-gradient-to-br from-blue-500/20 to-blue-500/10 rounded-xl flex items-center justify-center mb-3 group-hover:scale-110 transition-transform">
                <Users className="w-5 sm:w-6 h-5 sm:h-6 text-blue-400" />
              </div>
              <CardTitle className="text-base sm:text-lg text-techno">Characters</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs sm:text-sm text-techno/70 mb-3 sm:mb-4">Manage and customize your AI storytelling personas</p>
              <Link href="/characters">
                <Button variant="ghost" size="sm" className="w-full text-blue-400 hover:bg-blue-400/10 text-xs sm:text-sm">
                  Manage <Users className="w-3 sm:w-4 h-3 sm:h-4 ml-2" />
                </Button>
              </Link>
            </CardContent>
          </Card>

          <Card className="glass group hover:shadow-xl hover:scale-105 transition-all duration-300 border-white/20">
            <CardHeader className="pb-3">
              <div className="w-10 sm:w-12 h-10 sm:h-12 bg-gradient-to-br from-purple-500/20 to-purple-500/10 rounded-xl flex items-center justify-center mb-3 group-hover:scale-110 transition-transform">
                <BookOpen className="w-5 sm:w-6 h-5 sm:h-6 text-purple-400" />
              </div>
              <CardTitle className="text-base sm:text-lg text-techno">History</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs sm:text-sm text-techno/70 mb-3 sm:mb-4">Browse and manage your story collection</p>
              <Link href="/history">
                <Button variant="ghost" size="sm" className="w-full text-purple-400 hover:bg-purple-400/10 text-xs sm:text-sm">
                  Browse <Clock className="w-3 sm:w-4 h-3 sm:h-4 ml-2" />
                </Button>
              </Link>
            </CardContent>
          </Card>

          <Card className="glass group hover:shadow-xl hover:scale-105 transition-all duration-300 border-white/20">
            <CardHeader className="pb-3">
              <div className="w-10 sm:w-12 h-10 sm:h-12 bg-gradient-to-br from-green-500/20 to-green-500/10 rounded-xl flex items-center justify-center mb-3 group-hover:scale-110 transition-transform">
                <Settings className="w-5 sm:w-6 h-5 sm:h-6 text-green-400" />
              </div>
              <CardTitle className="text-base sm:text-lg text-techno">Settings</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs sm:text-sm text-techno/70 mb-3 sm:mb-4">Fine-tune AI parameters and preferences</p>
              <Link href="/settings">
                <Button variant="ghost" size="sm" className="w-full text-green-400 hover:bg-green-400/10 text-xs sm:text-sm">
                  Configure <Settings className="w-3 sm:w-4 h-3 sm:h-4 ml-2" />
                </Button>
              </Link>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Recent Activity */}
      {(loading || error || recentHistory.length > 0) && (
        <section className="container mx-auto px-4 sm:px-6 py-8 sm:py-12">
          <div className="max-w-4xl mx-auto">
            <div className="flex items-center gap-3 mb-4 sm:mb-6">
              <div className="w-6 sm:w-8 h-6 sm:h-8 bg-gradient-to-br from-gold/20 to-gold/10 rounded-lg flex items-center justify-center">
                <Clock className="w-3 sm:w-4 h-3 sm:h-4 text-gold" />
              </div>
              <h2 className="text-xl sm:text-2xl font-bold text-techno">Recent Creations</h2>
            </div>
            
            {loading ? (
              <Card className="glass border-white/20">
                <CardContent className="flex items-center justify-center py-8">
                  <div className="flex items-center gap-2 text-techno/60">
                    <div className="w-4 h-4 border-2 border-techno/30 border-t-techno rounded-full animate-spin"></div>
                    Loading recent stories...
                  </div>
                </CardContent>
              </Card>
            ) : error ? (
              <Card className="glass border-red-200 bg-red-50/50">
                <CardContent className="flex items-center justify-center py-8">
                  <div className="flex items-center gap-2 text-red-600">
                    <AlertCircle className="w-4 h-4" />
                    {error}
                  </div>
                </CardContent>
              </Card>
            ) : recentHistory.length > 0 ? (
              <>
                <div className="grid gap-3 sm:gap-4">
                  {recentHistory.map(record => (
                    <Card key={record.id} className="glass border-white/20 hover:border-gold/30 transition-colors">
                      <CardHeader className="pb-3">
                        <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2">
                          <div className="flex-1">
                            <CardTitle className="text-sm sm:text-base font-semibold text-techno/90 line-clamp-2">
                              {record.storyPrompt}
                            </CardTitle>
                            {record.character && (
                              <div className="text-xs sm:text-sm text-techno/70 mt-1">
                                <span className="inline-flex items-center gap-1">
                                  <Users className="w-3 h-3" />
                                  {record.character}
                                </span>
                              </div>
                            )}
                          </div>
                          <span className="text-xs text-techno/60 shrink-0">
                            {new Date(record.timestamp).toLocaleDateString()}
                          </span>
                        </div>
                      </CardHeader>
                      <CardContent className="space-y-3">
                        <CopyField label="Story" value={record.story} />
                        <CopyField label="Image Prompt" value={record.imagePrompt} />
                      </CardContent>
                    </Card>
                  ))}
                </div>
                
                <div className="text-center mt-4 sm:mt-6">
                  <Link href="/history">
                    <Button variant="outline" className="glass-border text-sm">
                      View All Stories <BookOpen className="w-3 sm:w-4 h-3 sm:h-4 ml-2" />
                    </Button>
                  </Link>
                </div>
              </>
            ) : null}
          </div>
        </section>
      )}
    </main>
  );
}

export default function Home() {
  return (
    <ClerkProtectedRoute>
      <HomeContent />
    </ClerkProtectedRoute>
  );
} 