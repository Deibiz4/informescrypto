from pathlib import Path
import json
from datetime import datetime
import shutil

BASE = Path(__file__).parent
reports_dir = BASE / 'reports'
# Important: We move reports to src so Vite can bundle/import them dynamically
dest_reports_dir = BASE / 'web' / 'src' / 'reports'
index_path = BASE / 'web' / 'src' / 'data' / 'reports-index.json'

def main():
    if not reports_dir.exists():
        print("No reports directory found")
        return

    dest_reports_dir.mkdir(parents=True, exist_ok=True)
    
    # Clean destination reports to avoid stale files? 
    # Optional: for now let's just overwrite existing ones and keep old ones.
    # actually, keeping old ones might be bad if we rename things, but let's be safe.

    files = sorted(reports_dir.glob('*.jsx'), key=lambda f: f.stat().st_mtime, reverse=True)
    
    index_data = []

    for f in files:
        # Copy file to src/reports
        shutil.copy2(f, dest_reports_dir / f.name)
        
        # Extract timestamp from filename if possible: crypto_report_YYYYMMDD_HHMM.jsx
        # Format: crypto_report_20251217_1122.jsx
        try:
            parts = f.stem.split('_')
            # parts: ['crypto', 'report', '20251217', '1122']
            if len(parts) >= 4:
                date_str = parts[2]
                time_str = parts[3]
                dt = datetime.strptime(f"{date_str}{time_str}", "%Y%m%d%H%M")
                display_date = dt.strftime("%Y-%m-%d %H:%M")
            else:
                # Fallback to file mtime
                dt = datetime.fromtimestamp(f.stat().st_mtime)
                display_date = dt.strftime("%Y-%m-%d %H:%M")
        except Exception as e:
            print(f"Error parsing date from {f.name}: {e}")
            dt = datetime.fromtimestamp(f.stat().st_mtime)
            display_date = dt.strftime("%Y-%m-%d %H:%M")

        index_data.append({
            'id': f.stem, # Unique ID for routing/key
            'fileName': f.name, # Filename to look up in glob import
            'title': f"Informe {display_date}",
            'date': display_date,
            'summary': 'Informe automático de criptomonedas'
        })

    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(index_data, ensure_ascii=False, indent=2), encoding='utf-8')
    
    print(f"Index rebuilt with {len(index_data)} reports.")
    print(f"Reports copied to {dest_reports_dir}")
    print(f"Index written to {index_path}")

if __name__ == '__main__':
    main()
