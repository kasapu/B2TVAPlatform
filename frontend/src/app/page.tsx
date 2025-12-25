"use client"

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/api'
import { Phone, Activity, Layers, TrendingUp } from 'lucide-react'
import type { CallStats, Call } from '@/types/call'
import type { Flow } from '@/types/flow'

export default function Dashboard() {
  const [stats, setStats] = useState<CallStats | null>(null)
  const [recentCalls, setRecentCalls] = useState<Call[]>([])
  const [flows, setFlows] = useState<Flow[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      setLoading(true)

      // Load stats, recent calls, and flows in parallel
      const [statsData, callsData, flowsData] = await Promise.all([
        api.getCallStats().catch(() => null),
        api.getCalls({ page: 1, limit: 5 }).catch(() => ({ calls: [] })),
        api.getFlows({ page: 1, limit: 5, is_active: true }).catch(() => ({ flows: [] }))
      ])

      setStats(statsData)
      setRecentCalls(callsData.calls || [])
      setFlows(flowsData.flows || [])
    } catch (error) {
      console.error('Failed to load dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  const formatDuration = (seconds?: number) => {
    if (!seconds) return 'N/A'
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getStatusBadge = (status: string) => {
    const variants: Record<string, 'default' | 'secondary' | 'destructive' | 'outline'> = {
      completed: 'default',
      in_progress: 'secondary',
      failed: 'destructive',
      transferred: 'outline'
    }
    return <Badge variant={variants[status] || 'outline'}>{status}</Badge>
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">B2T Voice Platform</h1>
              <p className="text-gray-500 mt-1">Conversational AI for Inbound Calls</p>
            </div>
            <div className="flex gap-3">
              <Link href="/flows">
                <Button variant="outline">
                  <Layers className="mr-2 h-4 w-4" />
                  Flows
                </Button>
              </Link>
              <Link href="/calls">
                <Button variant="outline">
                  <Phone className="mr-2 h-4 w-4" />
                  Call Logs
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600" />
          </div>
        ) : (
          <>
            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Total Calls</CardTitle>
                  <Phone className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{stats?.total_calls || 0}</div>
                  <p className="text-xs text-muted-foreground">All time</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Active Flows</CardTitle>
                  <Layers className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{flows.length}</div>
                  <p className="text-xs text-muted-foreground">Published flows</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Avg Duration</CardTitle>
                  <Activity className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">
                    {formatDuration(stats?.average_duration_seconds)}
                  </div>
                  <p className="text-xs text-muted-foreground">Per call</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
                  <TrendingUp className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">
                    {stats?.total_calls
                      ? Math.round(
                          ((stats.calls_by_status?.completed || 0) / stats.total_calls) * 100
                        )
                      : 0}
                    %
                  </div>
                  <p className="text-xs text-muted-foreground">Completed calls</p>
                </CardContent>
              </Card>
            </div>

            {/* Recent Calls & Active Flows */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Recent Calls */}
              <Card>
                <CardHeader>
                  <CardTitle>Recent Calls</CardTitle>
                  <CardDescription>Latest 5 inbound calls</CardDescription>
                </CardHeader>
                <CardContent>
                  {recentCalls.length === 0 ? (
                    <p className="text-sm text-muted-foreground text-center py-8">
                      No calls yet. Configure a flow and test it!
                    </p>
                  ) : (
                    <div className="space-y-4">
                      {recentCalls.map((call) => (
                        <div
                          key={call.id}
                          className="flex items-center justify-between p-3 border rounded-lg hover:bg-gray-50 transition"
                        >
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <Phone className="h-4 w-4 text-gray-400" />
                              <span className="font-mono text-sm">{call.caller_number}</span>
                            </div>
                            <p className="text-xs text-gray-500 mt-1">
                              {formatDuration(call.duration_seconds)} • {new Date(call.start_time).toLocaleString()}
                            </p>
                          </div>
                          <div>{getStatusBadge(call.status)}</div>
                        </div>
                      ))}
                    </div>
                  )}
                  <div className="mt-4">
                    <Link href="/calls">
                      <Button variant="outline" className="w-full">View All Calls</Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>

              {/* Active Flows */}
              <Card>
                <CardHeader>
                  <CardTitle>Active Flows</CardTitle>
                  <CardDescription>Published conversation flows</CardDescription>
                </CardHeader>
                <CardContent>
                  {flows.length === 0 ? (
                    <p className="text-sm text-muted-foreground text-center py-8">
                      No active flows. Create one to get started!
                    </p>
                  ) : (
                    <div className="space-y-4">
                      {flows.map((flow) => (
                        <div
                          key={flow.id}
                          className="flex items-center justify-between p-3 border rounded-lg hover:bg-gray-50 transition"
                        >
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <Layers className="h-4 w-4 text-blue-500" />
                              <span className="font-medium text-sm">{flow.name}</span>
                            </div>
                            <p className="text-xs text-gray-500 mt-1">
                              {flow.description || 'No description'}
                            </p>
                          </div>
                          <div className="flex gap-2">
                            {flow.is_published && (
                              <Badge variant="default">Published</Badge>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                  <div className="mt-4">
                    <Link href="/flows">
                      <Button variant="outline" className="w-full">Manage Flows</Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Quick Start Guide */}
            <Card className="mt-6">
              <CardHeader>
                <CardTitle>Quick Start Guide</CardTitle>
                <CardDescription>Get your voice platform up and running</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="p-4 border rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-bold">
                        1
                      </div>
                      <h3 className="font-semibold">Create a Flow</h3>
                    </div>
                    <p className="text-sm text-gray-600">
                      Design your conversation flow using our visual editor or use a sample flow.
                    </p>
                  </div>

                  <div className="p-4 border rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-bold">
                        2
                      </div>
                      <h3 className="font-semibold">Configure Twilio</h3>
                    </div>
                    <p className="text-sm text-gray-600">
                      Point your Twilio phone number to the webhook URL and publish your flow.
                    </p>
                  </div>

                  <div className="p-4 border rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-bold">
                        3
                      </div>
                      <h3 className="font-semibold">Test & Monitor</h3>
                    </div>
                    <p className="text-sm text-gray-600">
                      Call your number to test and monitor conversations in real-time via call logs.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </>
        )}
      </main>
    </div>
  )
}
