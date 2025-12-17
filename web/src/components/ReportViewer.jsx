import React, { Suspense, useMemo } from 'react';
import { ArrowLeft } from 'lucide-react';

// Dynamically import all JSX reports from the reports directory
const reportModules = import.meta.glob('../reports/*.jsx');

export default function ReportViewer({ reportFileName, onBack }) {
  // Construct the key for the glob import.
  // import.meta.glob keys are relative to the current file.
  // Since ReportViewer is in src/components/, and reports are in src/reports/,
  // we need to look up '../reports/filename.jsx'.
  const modulePath = `../reports/${reportFileName}`;

  const ReportComponent = useMemo(() => {
    if (!reportModules[modulePath]) {
      return null;
    }
    return React.lazy(reportModules[modulePath]);
  }, [modulePath]);

  if (!ReportComponent) {
    return (
      <div className="p-8 text-center text-red-400">
        <h2 className="text-xl font-bold">Report not found</h2>
        <p>Could not load {reportFileName}</p>
        <button 
          onClick={onBack}
          className="mt-4 px-4 py-2 bg-slate-700 rounded text-white hover:bg-slate-600"
        >
          Back to Index
        </button>
      </div>
    );
  }

  return (
    <div className="relative">
        {/* Floating back button or fixed header bar */}
        <div className="sticky top-0 z-10 bg-slate-900/90 backdrop-blur-md border-b border-slate-700 p-4 mb-4 flex items-center">
            <button 
                onClick={onBack} 
                className="flex items-center gap-2 text-slate-300 hover:text-white transition-colors"
                title="Volver al índice"
            >
                <ArrowLeft size={20} />
                <span className="font-semibold">Volver</span>
            </button>
        </div>

      <Suspense fallback={<div className="p-10 text-center text-slate-500">Cargando informe...</div>}>
        <ReportComponent />
      </Suspense>
    </div>
  );
}
