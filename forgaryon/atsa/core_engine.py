"""CLI for calibrated universal quantification; historical reproduction has its own adapter."""
from forgaryon.universal_engine import quantify, main
from forgaryon._quantification_v1.core_engine import PlanError,load_json,canonical
if __name__ == '__main__': raise SystemExit(main())
