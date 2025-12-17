import { useState } from 'react'
import { FileText, Calendar, ArrowRight, Search } from 'lucide-react'

export default function ReportsIndex({ reports = [], currentReportId, onSelectReport }) {
  const [filter, setFilter] = useState('')

  // Filter by search and exclude current report
  const filteredReports = reports.filter(r =>
    r.id !== currentReportId &&
    (r.title.toLowerCase().includes(filter.toLowerCase()) ||
      r.date.includes(filter))
  )

  return (
    <div className="font-sans">

      {/* Header Section */}
      <div className="flex flex-col md:flex-row justify-between items-center mb-8 gap-4">

        {/* Search Bar */}
        <div className="relative w-full md:w-96">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Search size={18} className="text-slate-500" />
          </div>
          <input
            type="text"
            placeholder="Buscar informe..."
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="w-full bg-slate-800/50 backdrop-blur border border-slate-700 text-slate-200 rounded-lg py-2 pl-10 pr-4 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 transition-all placeholder:text-slate-600 shadow-sm"
          />
        </div>
      </div>

      {/* Content */}
      {reports.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-10">
          <p className="text-slate-500">Cargando...</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredReports.map((r) => (
            <div
              key={r.id}
              onClick={() => onSelectReport(r)}
              className="group relative bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6 cursor-pointer hover:bg-slate-800/60 hover:border-emerald-500/30 transition-all duration-300 hover:shadow-xl hover:-translate-y-1 overflow-hidden"
            >
              {/* Hover Gradient Overlay */}
              <div className="absolute inset-0 bg-gradient-to-br from-emerald-500/0 via-emerald-500/0 to-emerald-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none" />

              <div className="flex justify-between items-start mb-4 relative">
                <div className="bg-slate-700/50 p-3 rounded-xl group-hover:bg-emerald-500/10 group-hover:text-emerald-400 transition-colors">
                  <FileText size={24} />
                </div>
                <span className="text-xs font-mono text-slate-400 bg-slate-900/50 px-3 py-1 rounded-full border border-slate-700/50 flex items-center gap-2">
                  <Calendar size={12} />
                  {r.date}
                </span>
              </div>

              <h3 className="text-xl font-bold text-slate-100 mb-2 group-hover:text-emerald-300 transition-colors">
                {r.title}
              </h3>

              <p className="text-slate-400 text-sm mb-6 line-clamp-2">
                {r.summary || "Informe diario de oportunidades y análisis de mercado."}
              </p>

              <div className="flex items-center text-emerald-400 font-semibold text-sm group-hover:translate-x-1 transition-transform">
                Ver Informe <ArrowRight size={16} className="ml-2" />
              </div>
            </div>
          ))}
        </div>
      )}

      {filteredReports.length === 0 && reports.length > 0 && (
        <div className="text-center py-12 text-slate-500">
          No se encontraron informes que coincidan con tu búsqueda.
        </div>
      )}
    </div>
  )
}

