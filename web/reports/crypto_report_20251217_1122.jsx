import React, { useState } from 'react';
import { TrendingUp, AlertCircle, Target, ArrowRight, Activity, DollarSign, BarChart2, Calendar } from 'lucide-react';

const CryptoReport = () => {
  const opportunities = [
  {
    "symbol": "ETHUSDT",
    "name": "Ethereum",
    "price": 2949.6,
    "score": 10,
    "distSMA": -3.91,
    "rsi": 61.9,
    "plan": {
      "entry": 2949.6,
      "sl": 2925.03,
      "tp1": 2981.54,
      "tp2": 3023.3,
      "risk": 24.57
    }
  },
  {
    "symbol": "BNBUSDT",
    "name": "Binancecoin",
    "price": 870.55,
    "score": 10,
    "distSMA": -1.42,
    "rsi": 54.3,
    "plan": {
      "entry": 870.55,
      "sl": 865.26,
      "tp1": 877.43,
      "tp2": 886.42,
      "risk": 5.29
    }
  },
  {
    "symbol": "SOLUSDT",
    "name": "Solana",
    "price": 128.36,
    "score": 10,
    "distSMA": -4.12,
    "rsi": 59.8,
    "plan": {
      "entry": 128.36,
      "sl": 127.27,
      "tp1": 129.77,
      "tp2": 131.62,
      "risk": 1.09
    }
  },
  {
    "symbol": "XRPUSDT",
    "name": "Ripple",
    "price": 1.93,
    "score": 10,
    "distSMA": -6.36,
    "rsi": 58.2,
    "plan": {
      "entry": 1.93,
      "sl": 1.91,
      "tp1": 1.94,
      "tp2": 1.97,
      "risk": 0.01
    }
  },
  {
    "symbol": "DOGEUSDT",
    "name": "Dogecoin",
    "price": 0.13,
    "score": 10,
    "distSMA": -6.98,
    "rsi": 50.2,
    "plan": {
      "entry": 0.13,
      "sl": 0.13,
      "tp1": 0.13,
      "tp2": 0.13,
      "risk": 0.0
    }
  },
  {
    "symbol": "LTCUSDT",
    "name": "Litecoin",
    "price": 78.96,
    "score": 10,
    "distSMA": -3.63,
    "rsi": 52.7,
    "plan": {
      "entry": 78.96,
      "sl": 78.37,
      "tp1": 79.73,
      "tp2": 80.73,
      "risk": 0.59
    }
  }
];
  const watchlist = [
  {
    "symbol": "BTCUSDT",
    "price": 86993.91,
    "score": 6,
    "reason": "Momentum (RSI=47.5)"
  },
  {
    "symbol": "LINKUSDT",
    "price": 12.77,
    "score": 6,
    "reason": "Momentum (RSI=47.1)"
  },
  {
    "symbol": "AVAXUSDT",
    "price": 12.23,
    "score": 6,
    "reason": "Valor (dist=-9.6%)"
  },
  {
    "symbol": "SHIBUSDT",
    "price": 0.0,
    "score": 6,
    "reason": "Momentum (RSI=42.4), Funding"
  },
  {
    "symbol": "BCHUSDT",
    "price": 545.8,
    "score": 6,
    "reason": "Momentum (RSI=49.1)"
  },
  {
    "symbol": "TRXUSDT",
    "price": 0.28,
    "score": 6,
    "reason": "Momentum (RSI=44.3)"
  },
  {
    "symbol": "ADAUSDT",
    "price": 0.38,
    "score": 2,
    "reason": "Valor (dist=-8.7%), Momentum (RSI=39.9)"
  },
  {
    "symbol": "DOTUSDT",
    "price": 1.88,
    "score": 2,
    "reason": "Valor (dist=-11.3%), Momentum (RSI=43.4)"
  },
  {
    "symbol": "NEARUSDT",
    "price": 1.55,
    "score": 2,
    "reason": "Valor (dist=-9.5%), Momentum (RSI=49.4)"
  },
  {
    "symbol": "UNIUSDT",
    "price": 5.11,
    "score": 2,
    "reason": "Valor (dist=-9.1%), Momentum (RSI=40.8)"
  },
  {
    "symbol": "PEPEUSDT",
    "price": 0.0,
    "score": 2,
    "reason": "Valor (dist=-8.7%), Momentum (RSI=46.2), Funding"
  }
];
  const reportDate = '17 de December, 2025 - 11:22';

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
        
        {/* Section: Top Opportunities */}
        <section>
          <div className="flex items-center gap-3 mb-6">
            <TrendingUp className="text-emerald-400" size={28} />
            <h2 className="text-2xl font-bold text-white">Oportunidades de Compra (Score 10/10)</h2>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {opportunities.map((asset) => (
              <div key={asset.symbol} className="bg-slate-800 rounded-xl overflow-hidden border border-slate-700 shadow-lg hover:border-emerald-500/50 transition-all duration-300">
                {/* Card Header */}
                <div className="bg-slate-800 p-4 border-b border-slate-700 flex justify-between items-center">
                  <div>
                    <h3 className="font-bold text-lg text-white">{asset.symbol}</h3>
                    <p className="text-emerald-400 font-mono text-sm">${asset.price.toFixed(2)}</p>
                  </div>
                  <div className="flex flex-col items-end">
                    <span className="bg-emerald-500/20 text-emerald-300 text-xs px-2 py-1 rounded font-bold mb-1">SCORE {asset.score}</span>
                    <span className="text-xs text-slate-400">RSI: {asset.rsi}</span>
                  </div>
                </div>

                {/* Trading Plan Visualization */}
                <div className="p-5 space-y-4">
                  <div className="flex justify-between text-sm text-slate-400 mb-2">
                    <span>Plan de Trading</span>
                    <span>Riesgo: ${asset.plan.risk}</span>
                  </div>

                  {/* Visual Steps */}
                  <div className="relative pl-4 border-l-2 border-slate-600 space-y-6">
                    
                    {/* Entry */}
                    <div className="relative">
                      <div className="absolute -left-[21px] bg-blue-500 rounded-full p-1 border-2 border-slate-800">
                        <ArrowRight size={12} className="text-white" />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm font-medium text-blue-300">Entrada</span>
                        <span className="font-mono text-white">${asset.plan.entry.toFixed(2)}</span>
                      </div>
                    </div>

                    {/* TP1 */}
                    <div className="relative">
                      <div className="absolute -left-[21px] bg-emerald-500 rounded-full p-1 border-2 border-slate-800">
                        <Target size={12} className="text-white" />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm font-medium text-emerald-300">Objetivo 1</span>
                        <span className="font-mono text-white">${asset.plan.tp1.toFixed(2)}</span>
                      </div>
                    </div>

                    {/* TP2 */}
                    <div className="relative">
                      <div className="absolute -left-[21px] bg-emerald-600 rounded-full p-1 border-2 border-slate-800">
                        <Target size={12} className="text-white" />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm font-medium text-emerald-300">Objetivo 2</span>
                        <span className="font-mono text-white">${asset.plan.tp2.toFixed(2)}</span>
                      </div>
                    </div>

                    {/* Stop Loss */}
                    <div className="relative">
                      <div className="absolute -left-[21px] bg-red-500 rounded-full p-1 border-2 border-slate-800">
                        <AlertCircle size={12} className="text-white" />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm font-medium text-red-300">Stop Loss</span>
                        <span className="font-mono text-white">${asset.plan.sl.toFixed(2)}</span>
                      </div>
                    </div>

                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Section: Watchlist / Non-Convergent */}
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
                    <td className="p-4 font-mono text-slate-300">{item.price !== "-" ? `$${item.price.toLocaleString()}` : "-"}</td>
                    <td className="p-4">
                      <span className={`px-2 py-1 rounded text-xs font-bold ${
                        item.score >= 6 ? 'bg-amber-500/20 text-amber-300' : 'bg-red-500/20 text-red-300'
                      }`}>
                        {item.score}/10
                      </span>
                    </td>
                    <td className="p-4 text-slate-400 italic">
                       {item.reason}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Footer */}
        <footer className="text-center text-slate-500 text-sm pt-8 border-t border-slate-800">
          <p>Los datos mostrados no constituyen asesoramiento financiero. Opera bajo tu propio riesgo.</p>
        </footer>

      </main>
    </div>
  );
};

export default CryptoReport;
