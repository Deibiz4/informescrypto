import { useState, useEffect } from 'react'
import ReportsIndex from './components/ReportsIndex'
import ReportViewer from './components/ReportViewer'

function App() {
  const [indexData, setIndexData] = useState([])
  const [selectedReport, setSelectedReport] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Load index data
    import('./data/reports-index.json')
      .then((m) => {
        const data = m.default || m
        setIndexData(data)
        if (data.length > 0) {
          setSelectedReport(data[0]) // Default to latest
        }
        setLoading(false)
      })
      .catch((e) => {
        console.error("Failed to load index", e)
        setLoading(false)
      })
  }, [])

  const handleSelectReport = (report) => {
    setSelectedReport(report)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  if (loading) {
    return <div className="min-h-screen bg-slate-900 text-slate-100 flex items-center justify-center">Cargando...</div>
  }

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 font-sans pb-20">

      {/* Latest / Selected Report */}
      {selectedReport ? (
        <ReportViewer
          reportFileName={selectedReport.fileName}
          // We remove the onBack button logic since we always show the report
          onBack={() => { }}
          isLatest={indexData.length > 0 && indexData[0].id === selectedReport.id}
        />
      ) : (
        <div className="min-h-screen flex items-center justify-center">
          <p className="text-xl text-slate-500">No hay informes disponibles.</p>
        </div>
      )}

      {/* Divider */}
      <div className="max-w-6xl mx-auto px-6 my-12">
        <div className="h-px bg-slate-800 w-full"></div>
      </div>

      {/* Reports Archive */}
      <div className="max-w-6xl mx-auto px-4 md:px-8">
        <h2 className="text-2xl font-bold mb-6 text-slate-300 px-2">Historial de Informes</h2>
        <ReportsIndex
          reports={indexData}
          currentReportId={selectedReport?.id}
          onSelectReport={handleSelectReport}
        />
      </div>
    </div>
  )
}

export default App

