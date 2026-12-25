"""Copy the definition to an ignored workspace and point it at the existing exports."""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPORTS = ROOT.parent / "data" / "exports"
LOCAL = ROOT / "local"


def main():
    """Create a fresh working project without editing any source data."""
    for table in ("properties", "users", "activity_events", "leads", "payments"):
        if not (EXPORTS / f"{table}.csv").is_file():
            raise SystemExit(f"Missing {table}.csv in data/exports.")
    if LOCAL.exists():
        raise SystemExit("Local project exists. Reopen it or rename the local folder before preparing again.")

    LOCAL.mkdir()
    shutil.copy2(ROOT / "RealEstate_IQ.pbip", LOCAL)
    for folder in ("RealEstate_IQ.Report", "RealEstate_IQ.SemanticModel"):
        shutil.copytree(ROOT / folder, LOCAL / folder, ignore=shutil.ignore_patterns(".pbi"))
    model_path = LOCAL / "RealEstate_IQ.SemanticModel" / "model.bim"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    parameter = next(x for x in model["model"]["expressions"] if x["name"] == "ExportFolder")
    parameter["expression"] = parameter["expression"].replace("data/exports", str(EXPORTS))
    model_path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Open powerbi/local/RealEstate_IQ.pbip and choose Home > Refresh.")


if __name__ == "__main__":
    main()
