// src/app/page.tsx
"use client";

import React, { useState, useEffect } from 'react';
import { 
  Satellite, 
  Activity, 
  ShieldCheck, 
  AlertTriangle, 
  Zap, 
  Database,
  Cpu,
  Clock,
  ArrowUpRight,
  RefreshCw
} from 'lucide-react';
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  AreaChart,
  Area
} from 'recharts';
import { motion, AnimatePresence } from 'framer-motion';

// Mock Data Generator
const generateMockData = () => {
  const data = [];
  const now = new Date();
  for (let i = 20; i >= 0; i--) {
    data.push({
      time: new Date(now.getTime() - i * 5000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
      value: Math.floor(Math.random() * 40) + 60,
    });
  }
  return data;
};

const STATS = [
  { label: 'Uptime', value: '99.99%', icon: Clock, color: 'text-blue-500' },
  { label: 'Throughput', value: '124k/s', icon: Zap, color: 'text-yellow-500' },
  { label: 'Valid Packets', value: '1.2M', icon: ShieldCheck, color: 'text-green-500' },
  { label: 'Latency', value: '342ms', icon: Activity, color: 'text-purple-500' },
];

export default function Dashboard() {
  const [chartData, setChartData] = useState(generateMockData());
  const [isLive, setIsLive] = useState(true);

  useEffect(() => {
    if (!isLive) return;
    const interval = setInterval(() => {
      setChartData(prev => {
        const newData = [...prev.slice(1)];
        newData.push({
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
          value: Math.floor(Math.random() * 40) + 60,
        });
        return newData;
      });
    }, 5000);
    return () => clearInterval(interval);
  }, [isLive]);

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white font-sans selection:bg-blue-500/30">
      {/* Top Navigation */}
      <nav className="border-b border-white/5 bg-black/50 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center shadow-lg shadow-blue-600/20">
              <Satellite className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight">Satellite<span className="text-blue-500">Telemetry</span></h1>
              <p className="text-[10px] text-white/40 uppercase tracking-widest font-medium">Mission Control v4.0</p>
            </div>
          </div>
          
          <div className="flex items-center gap-6">
            <div className="flex items-center gap-2 px-3 py-1 bg-green-500/10 border border-green-500/20 rounded-full">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              <span className="text-xs font-medium text-green-500">Pipeline Online</span>
            </div>
            <button className="p-2 hover:bg-white/5 rounded-lg transition-colors">
              <RefreshCw className={`w-5 h-5 text-white/60 ${isLive ? 'animate-spin-slow' : ''}`} />
            </button>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-6 py-10 space-y-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {STATS.map((stat, i) => (
            <motion.div 
              key={stat.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="bg-white/[0.03] border border-white/5 rounded-2xl p-6 hover:border-white/10 transition-colors group"
            >
              <div className="flex items-center justify-between mb-4">
                <div className={`p-2 rounded-lg bg-white/5 group-hover:scale-110 transition-transform ${stat.color}`}>
                  <stat.icon className="w-5 h-5" />
                </div>
                <div className="text-[10px] font-bold text-white/20 uppercase tracking-wider">Live</div>
              </div>
              <div className="space-y-1">
                <h3 className="text-white/50 text-sm font-medium">{stat.label}</h3>
                <div className="text-2xl font-bold tracking-tight flex items-baseline gap-2">
                  {stat.value}
                  <span className="text-xs font-medium text-green-500">+2.4%</span>
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Chart Section */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <motion.div 
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            className="lg:col-span-2 bg-white/[0.03] border border-white/5 rounded-3xl p-8"
          >
            <div className="flex items-center justify-between mb-8">
              <div>
                <h2 className="text-xl font-bold">Signal Intensity</h2>
                <p className="text-sm text-white/40">Real-time telemetry stream from SAT-982</p>
              </div>
              <div className="flex gap-2">
                <button className="px-4 py-2 bg-white/5 rounded-xl text-xs font-medium border border-white/10 hover:bg-white/10 transition-colors">1H</button>
                <button className="px-4 py-2 bg-blue-600 rounded-xl text-xs font-medium shadow-lg shadow-blue-600/20">LIVE</button>
              </div>
            </div>
            
            <div className="h-[350px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData}>
                  <defs>
                    <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#3B82F6" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(255,255,255,0.05)" />
                  <XAxis 
                    dataKey="time" 
                    axisLine={false} 
                    tickLine={false} 
                    tick={{ fill: 'rgba(255,255,255,0.3)', fontSize: 10 }}
                    minTickGap={30}
                  />
                  <YAxis 
                    axisLine={false} 
                    tickLine={false} 
                    tick={{ fill: 'rgba(255,255,255,0.3)', fontSize: 10 }}
                  />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#111', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px' }}
                    itemStyle={{ color: '#fff' }}
                  />
                  <Area 
                    type="monotone" 
                    dataKey="value" 
                    stroke="#3B82F6" 
                    strokeWidth={3}
                    fillOpacity={1} 
                    fill="url(#colorValue)" 
                    animationDuration={1000}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </motion.div>

          <motion.div 
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="space-y-6"
          >
            <div className="bg-white/[0.03] border border-white/5 rounded-3xl p-6">
              <h3 className="font-bold mb-4 flex items-center gap-2 text-sm">
                <Database className="w-4 h-4 text-blue-500" />
                Infrastructure Health
              </h3>
              <div className="space-y-4">
                {[
                  { name: 'Kafka Cluster', status: 'Healthy', val: 92 },
                  { name: 'TimescaleDB', status: 'Active', val: 88 },
                  { name: 'Flink Cluster', status: 'Processing', val: 95 },
                  { name: 'OTEL Collector', status: 'Online', val: 100 },
                ].map((node) => (
                  <div key={node.name} className="space-y-2">
                    <div className="flex justify-between text-xs">
                      <span className="text-white/60">{node.name}</span>
                      <span className="text-blue-500 font-medium">{node.status}</span>
                    </div>
                    <div className="h-1.5 w-full bg-white/5 rounded-full overflow-hidden">
                      <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: `${node.val}%` }}
                        className="h-full bg-blue-600 rounded-full"
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-blue-600 rounded-3xl p-6 shadow-2xl shadow-blue-600/30 relative overflow-hidden group">
              <div className="absolute -right-4 -bottom-4 w-24 h-24 bg-white/10 rounded-full blur-2xl group-hover:scale-150 transition-transform duration-700" />
              <h3 className="font-bold text-white mb-2 flex items-center gap-2">
                <ShieldCheck className="w-5 h-5" />
                Security Status
              </h3>
              <p className="text-white/80 text-xs mb-4 leading-relaxed">
                All telemetry data is currently being signed and verified against the satellite master key.
              </p>
              <button className="w-full py-3 bg-white text-blue-600 rounded-2xl text-xs font-bold hover:bg-white/90 transition-colors">
                View Security Logs
              </button>
            </div>
          </motion.div>
        </div>

        {/* Recent Activity */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white/[0.03] border border-white/5 rounded-3xl overflow-hidden"
        >
          <div className="px-8 py-6 border-b border-white/5 flex items-center justify-between">
            <h2 className="text-lg font-bold">Recent Telemetry</h2>
            <button className="text-xs text-blue-500 font-bold hover:underline">View All Records</button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr className="text-[10px] font-bold text-white/20 uppercase tracking-widest border-b border-white/5">
                  <th className="px-8 py-4">Satellite ID</th>
                  <th className="px-8 py-4">Parameter</th>
                  <th className="px-8 py-4">Value</th>
                  <th className="px-8 py-4">Status</th>
                  <th className="px-8 py-4 text-right">Timestamp</th>
                </tr>
              </thead>
              <tbody className="text-sm">
                {[
                  { id: 'SAT-982', param: 'battery_voltage', val: '24.2V', status: 'Valid', time: '12:45:01' },
                  { id: 'SAT-982', param: 'cpu_temp', val: '45.1C', status: 'Valid', time: '12:44:56' },
                  { id: 'SAT-421', param: 'gyro_x', val: '0.021', status: 'Valid', time: '12:44:52' },
                  { id: 'SAT-105', param: 'signal_strength', val: '-64dBm', status: 'Valid', time: '12:44:48' },
                ].map((row, i) => (
                  <tr key={i} className="border-b border-white/5 hover:bg-white/[0.02] transition-colors group">
                    <td className="px-8 py-4 font-medium">{row.id}</td>
                    <td className="px-8 py-4 text-white/60">{row.param}</td>
                    <td className="px-8 py-4 font-mono">{row.val}</td>
                    <td className="px-8 py-4">
                      <span className="px-2 py-1 bg-green-500/10 text-green-500 rounded-md text-[10px] font-bold uppercase tracking-tight">
                        {row.status}
                      </span>
                    </td>
                    <td className="px-8 py-4 text-right text-white/40 tabular-nums">{row.time}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </motion.div>
      </main>

      <style jsx global>{`
        @keyframes spin-slow {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        .animate-spin-slow {
          animation: spin-slow 8s linear infinite;
        }
      `}</style>
    </div>
  );
}
