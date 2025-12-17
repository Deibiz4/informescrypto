import React from 'react';
import { TrendingUp, AlertCircle, Target, ArrowRight, Activity, Calendar } from 'lucide-react';
import reportData from '../data/latest-report.json';

export default function CryptoReport() {
  const { opportunities = [], watchlist = [], reportDate = 'N/A' } = reportData || {};

  if (!opportunities.length) {
    return (
      <div className="min-h-screen bg-slate-900 text-slate-100 flex items-center justify-center">
        <div className="text-center">
          <AlertCircle size={48} className="mx-auto text-red-400 mb-4" />
          <h2 className="text-xl">No hay datos disponibles</h2>
          <pre className="text-left text-xs mt-4 max-w-xl overflow-auto">{JSON.stringify(reportData, null, 2)}</pre>
        </div>
      </div>
    );
  }

  const formatPrice = (p) => (p === '-' || p === null || p === undefined) ? '-' : (Number(p).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }));

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 p-4 md:p-8 font-sans">
      {/* Header */}
      <header className="max-w-6xl mx-auto mb-10 text-center md:text-left border-b border-slate-700 pb-6">
        <div className="flex flex-col md:flex-row justify-between items-center gap-4">
          <div>
            <h1 className="text-3xl md:text-4xl font-bold bg-gradient-to-r from-emerald-400 to-cyan-400 bg-clip-text text-transparent">
              Informe Diario Cripto
            </h1>
            <p className="text-slate-400 mt-2 flex items-center gap-2 justify-center md:justify-start">
              <Calendar size={18} />
              {reportDate}
            </p>
          </div>
          <div className="bg-slate-800 px-4 py-2 rounded-lg border border-slate-700">
            <span className="text-emerald-400 font-bold text-xl">{opportunities.length}</span>
            <span className="text-slate-300 ml-2">Oportunidades Top</span>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto space-y-12">
        {/* Top Opportunities */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <TrendingUp className="text-emerald-400" size={28} />
            <h2 className="text-2xl font-bold text-white">Oportunidades de Compra (Score 10/10)</h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {opportunities.map((asset) => (
              <div key={asset.symbol} className="bg-slate-800 rounded-xl overflow-hidden border border-slate-700 shadow-lg hover:border-emerald-500/50 transition-all duration-300">
                <div className="bg-slate-800 p-4 border-b border-slate-700 flex justify-between items-center">
                  <div>
                    <h3 className="font-bold text-lg text-white">{asset.symbol}</h3>
                    <p className="text-emerald-400 font-mono text-sm">${formatPrice(asset.price)}</p>
                  </div>
                  <div className="flex flex-col items-end">
                    <span className="bg-emerald-500/20 text-emerald-300 text-xs px-2 py-1 rounded font-bold mb-1">SCORE {asset.score}</span>
                    <span className="text-xs text-slate-400">RSI: {asset.rsi}</span>
                  </div>
                </div>

                <div className="p-5 space-y-4">
                  <div className="flex justify-between text-sm text-slate-400 mb-2">
                    <span>Plan de Trading</span>
                    <span>Riesgo: ${formatPrice(asset.plan?.risk)}</span>
                  </div>

                  <div className="relative pl-4 border-l-2 border-slate-600 space-y-6">
                    <div className="relative">
                      <div className="absolute -left-[21px] bg-blue-500 rounded-full p-1 border-2 border-slate-800">
                        <ArrowRight size={12} className="text-white" />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm font-medium text-blue-300">Entrada</span>
                        <span className="font-mono text-white">${formatPrice(asset.plan?.entry)}</span>
                      </div>
                    </div>

                    <div className="relative">
                      <div className="absolute -left-[21px] bg-emerald-500 rounded-full p-1 border-2 border-slate-800">
                        <Target size={12} className="text-white" />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm font-medium text-emerald-300">Objetivo 1</span>
                        <span className="font-mono text-white">${formatPrice(asset.plan?.tp1)}</span>
                      </div>
                    </div>

                    <div className="relative">
                      <div className="absolute -left-[21px] bg-emerald-600 rounded-full p-1 border-2 border-slate-800">
                        <Target size={12} className="text-white" />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm font-medium text-emerald-300">Objetivo 2</span>
                        <span className="font-mono text-white">${formatPrice(asset.plan?.tp2)}</span>
                      </div>
                    </div>

                    <div className="relative">
                      <div className="absolute -left-[21px] bg-red-500 rounded-full p-1 border-2 border-slate-800">
                        <AlertCircle size={12} className="text-white" />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm font-medium text-red-300">Stop Loss</span>
                        <span className="font-mono text-white">${formatPrice(asset.plan?.sl)}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        <section className="bg-slate-800/50 rounded-xl p-6 border border-slate-700">
          <div className="flex items-center gap-3 mb-6">
            <Activity className="text-amber-400" size={28} />
            <div>
              <h2 className="text-2xl font-bold text-white">En Observación (No Convergentes)</h2>
              <p className="text-slate-400 text-sm">Activos que aún no cumplen todos los criterios para entrar.</p>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-900/50 text-slate-300 uppercase font-semibold">
                <tr>
                  <th className="p-4 rounded-tl-lg">Activo</th>
                  <th className="p-4">Precio</th>
                  <th className="p-4">Puntuación</th>
                  <th className="p-4 rounded-tr-lg">Razón de Espera</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700">
                {watchlist.map((item, index) => (
                  <tr key={index} className="hover:bg-slate-700/30 transition-colors">
                    <td className="p-4 font-bold text-white">{item.symbol}</td>
                    <td className="p-4 font-mono text-slate-300">{item.price !== '-' ? `$${formatPrice(item.price)}` : '-'}</td>
                    <td className="p-4">
                      <span className={`px-2 py-1 rounded text-xs font-bold ${item.score >= 6 ? 'bg-amber-500/20 text-amber-300' : 'bg-red-500/20 text-red-300'}`}>
                        {item.score}/10
                      </span>
                    </td>
                    <td className="p-4 text-slate-400 italic">{item.motivo || item.reason || item.reason || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <footer className="text-center text-slate-500 text-sm pt-8 border-t border-slate-800">
          <p>Los datos mostrados no constituyen asesoramiento financiero. Opera bajo tu propio riesgo.</p>
        </footer>
      </main>
    </div>
  );
}
